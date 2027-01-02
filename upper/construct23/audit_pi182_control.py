"""Small Pi182 interface audit. No orbit census or tail enumeration."""
from pathlib import Path
import hashlib,sys,zipfile,json
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"lower/h200"))
from model import moves,frames,solved,step,play,undo
D=Path(__file__).with_name("pi182-control")
SHA="4fcb8e92f9007f64424250646da6399ee22a7ad0103151013d488cfbde4b4ec7"
H={3,4,6,7,11,12,14,15}

def sha(b): return hashlib.sha256(b).hexdigest()
def main():
    raw=(D/"FTO-orbit-933120.zip").read_bytes()
    assert sha(raw)==SHA
    with zipfile.ZipFile(D/"FTO-orbit-933120.zip") as z:
        model=[bytes.fromhex(x) for x in z.read("model.txt").decode().split()]
        assert model[:16]==list(moves) and model[16:28]==frames
        assert len(model)==36
        pairs=list(zip(model[28::2],model[29::2]))
        assert len(pairs)==4
        heads=[]
        for file in ("prefixes.txt","repair.txt","last.txt"):
            for line in z.read(file).decode().splitlines():
                g,w,*_=line.split(); g=int(g); word=[int(c,16) for c in w]
                for transform,(p,c) in enumerate(pairs):
                    def transform_state(s): return step(c,step(s,p))
                    tg=frames.index(transform_state(frames[g]))
                    translated=[]
                    for m in word:
                        matches=[n for n in range(16) if step(moves[m],p)==step(p,moves[n])]
                        assert len(matches)==1
                        translated.append(matches[0])
                    end=play(frames[g],word)
                    assert play(frames[tg],translated)==transform_state(end)
                    assert len(translated)<=23
                    heads.append((file,g,w,transform,tg,translated))
        example=z.read("example.txt").decode().splitlines()
        state=bytes.fromhex(example[0])
        solution=[int(c,16) for c in example[1].split()[1]]
        goal=frames.index(play(state,solution))
        scramble=undo(solution)
        matches=[]
        for file,g,w,a,tg,head in heads:
            tail=scramble[len(head):]
            if tg==goal and scramble[:len(head)]==head and len(tail)<=6 and set(tail)<=H:
                assert play(frames[tg],head+tail)==state
                matches.append(dict(source=file,original_goal=g,original_word=w,
                                    transform=a,goal=tg,tail=tail))
        assert matches and len(solution)<=23
        for m in H:
            active=lambda i: i<24 or 36<=i<45 or 51<=i<54
            assert all(active(moves[m][i])==active(i) for i in range(60))
        report=dict(archive_sha256=SHA,moves_matched=16,goal_frames_matched=12,
            head_replays=len(heads),head_lengths=sorted({len(h[-1]) for h in heads}),
            h_moves=sorted(H),partition_checks=60*len(H),example_goal=goal,
            example_solution="".join(format(m,"x") for m in solution),example_matches=matches,
            scope="Native model agreement, expanded prefix transports and one physical example only. No tail-bank or 933120-state census.")
        (D/"audit.json").write_text(json.dumps(report,indent=2)+"\n")
        print(json.dumps(report))
if __name__=="__main__": main()
