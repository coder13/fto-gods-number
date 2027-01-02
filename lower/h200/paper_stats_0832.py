"""Recompute the 08:32 UTC frozen paper statistics."""
import paper_stats

paper_stats.SNAPSHOT = paper_stats.ROOT / 'audits/20261231-0832'

if __name__ == '__main__':
    paper_stats.main()
