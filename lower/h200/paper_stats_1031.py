"""Recompute the 10:31 UTC frozen paper statistics."""
import paper_stats

paper_stats.SNAPSHOT = paper_stats.ROOT / 'audits/20261231-1031'
original_stats = paper_stats.stats


def recorded_stats():
    data = original_stats()
    data['recorded_solution_bound'] = data.pop('maximum_supplied_length')
    return data


paper_stats.stats = recorded_stats

if __name__ == '__main__':
    paper_stats.main()
