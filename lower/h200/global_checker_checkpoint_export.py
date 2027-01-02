"""Export the checkpoint witness as a native scramble for exact search."""
import argparse
import json
from pathlib import Path

from model import moves, play, solved, require
from positive import convert, stickers32
from audit_rows import physical_maps, physical_play


def export(data):
    words=[[i] for i in range(8)]
    def expand(recipe):
        out=[]
        for i in recipe:
            require(0<abs(i)<=len(words),"recipe reference")
            w=words[abs(i)-1]
            out.extend(w if i>0 else [m^8 for m in reversed(w)])
        return out
    for recipe in data["strong_recipes"][8:]:
        words.append(expand(recipe))
    w=expand(data["target_recipe"])
    state=bytes.fromhex(data["state"])
    require(play(solved,w)==state,"native replay")
    require(convert.project(physical_play(stickers32.SOLVED,w,physical_maps()))==state,
            "physical replay")
    return "center-checkpoint-witness\t"+state.hex()+"\t"+"".join(format(m,"x") for m in w)+"\n"


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("witness",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    a.output.write_text(export(json.loads(a.witness.read_text())))
