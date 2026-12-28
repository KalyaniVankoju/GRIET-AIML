"""GRIET D04 one-hour reference: Sales project, faithful to full-day v3.0 data schema."""
import argparse
import csv
import hashlib
import random
from pathlib import Path

import matplotlib
matplotlib.use('Agg')  # produce PNG without opening a window
import matplotlib.pyplot as plt
import pandas as pd


def rng_for(roll, domain):
    token = hashlib.sha256(f"GRIET-D04-v1|{roll}|{domain}".encode()).digest()
    return random.Random(int.from_bytes(token[:8], 'big'))


def write_csv(folder, name, headers, rows):
    with (folder / name).open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)


def main(roll='25', base=Path('data')):
    folder = base / f'roll_{roll}'
    innings = pd.read_csv(folder / 'ipl_innings.csv')
    players = pd.read_csv(folder / 'ipl_players.csv')
    assert (len(innings), len(players)) == (36, 12)

    assert players['player_id'].is_unique
    print('M01 sources: innings=36, players=12; player IDs are unique')

    # M02 keep one row per player and sum their innings runs.
    prior = innings.groupby('player_id', as_index=False)['runs'].sum()
    assert int(prior['runs'].sum()) == int(innings['runs'].sum())
    print('M02 old-tool grand runs:', int(prior['runs'].sum()))

    # M03 retain innings and attach exactly one player record each.
    with_player = innings.merge(
        players, on='player_id', how='left',
        validate='many_to_one', indicator=True
    )
    assert len(with_player) == len(innings) and (with_player['_merge'] == 'both').all()
    with_player = with_player.drop(columns=['_merge'])
    assert with_player['runs'].notna().all()
    print('M03 joined rows / IDs:', len(with_player), with_player['player_id'].nunique())

    # M04 find total runs per player, then select the top player in each team.
    grouped = (with_player.groupby(['team', 'player_id', 'player_name'], as_index=False)
               ['runs'].sum())
    assert len(grouped) == 12
    assert int(grouped['runs'].sum()) == int(innings['runs'].sum())

    ranked = (grouped.sort_values(['team', 'runs'], ascending=[True, False])
              .drop_duplicates('team')
              .sort_values('team')
              .reset_index(drop=True))
    
    sorted_ranked = ranked.sort_values(
        ['player_id', 'player_name', 'team'],
        ascending=[True, True, True]
    ).reset_index(drop=True)

    assert len(ranked) == 4
    print('M04 team player runs:', grouped[['team', 'player_name', 'runs']].values.tolist())
    print('M04 team winners:', sorted_ranked[['team', 'player_name', 'runs']].values.tolist())
    print(grouped)

   
    pivot = (with_player.pivot_table(index='team', columns='match_id',
                                     values='runs', aggfunc='sum', fill_value=0)
             .sort_index().sort_index(axis=1))
    assert pivot.shape == (4, 3)
    assert int(pivot.to_numpy().sum()) == int(with_player['runs'].sum())

    team_totals = pivot.sum(axis=1)
    fig, ax = plt.subplots(figsize=(7, 4))
    team_totals.plot.bar(ax=ax, color='#2979b9')
    ax.set(title='D04 synthetic IPL runs by team', xlabel='Team', ylabel='Total Runs')
    fig.tight_layout()
    target = folder / 'Runs_by_team.png'
    fig.savefig(target, dpi=130)
    plt.close(fig)
    assert target.stat().st_size > 1000

    print('M05 team totals runs:', team_totals.to_dict())
    print('M05 pivot total runs:', int(pivot.to_numpy().sum()))
    print('M05 saved:', target)
    return grouped, pivot
if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--roll', default='25')
    args = parser.parse_args()
    main(args.roll)