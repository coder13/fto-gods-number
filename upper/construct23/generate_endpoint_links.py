"""Emit small independent kernel checks for each physical endpoint."""
from pathlib import Path
here = Path(__file__).resolve().parent
for group in range(8):
    indices = list(range(max(1,4*group), min(4*group+4,29)))
    text = f"""import EndpointLinkSpec
namespace Fto.Construct23.EndpointLinks{group}
open Fto.Construct23.EndpointLinkSpec
set_option maxRecDepth 100000
set_option maxHeartbeats 0
"""
    for i in indices:
        text += f"theorem check{i} : Good {i} := by\n  unfold Good\n  decide +kernel\n"
    text += f"end Fto.Construct23.EndpointLinks{group}\n"
    (here / f"EndpointLinks{group}.lean").write_text(text)
