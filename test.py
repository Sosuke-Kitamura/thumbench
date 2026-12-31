import random
import subprocess

def pgm(w, h, pixels):
    return f'P5\n{w} {h}\n255\n'.encode() + bytes(pixels)

rng = random.Random(42)
for mode in ('full', 'stream'):
    def run(blob):
        return subprocess.run(['./thumb', mode], input=blob, capture_output=True)

    for w,h in [(2,2),(4,6),(18,12),(64,32),(2,100),(100,2)]:
        data = [rng.randrange(256) for _ in range(w*h)]
        out = [int(sum(data[(y+j)*w+x+i] for i in range(2) for j in range(2))/4+0.5)
               for y in range(0,h,2) for x in range(0,w,2)]
        assert run(pgm(w,h,data)).check_returncode() is None
        assert run(pgm(w,h,data)).stdout == pgm(w//2,h//2,out)
    for pixels, expected in [([255]*4,255),([0,0,0,2],1),([0]*4,0)]:
        assert run(pgm(2,2,pixels)).stdout == pgm(1,1,[expected])
    for bad in [b'',pgm(2,2,[0]*3),pgm(3,2,[1]*6),pgm(0,2,[]),b'P2\n2 2\n255\n1234']:
        assert run(bad).returncode != 0
    print(mode, 'passed')
