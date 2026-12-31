import statistics
import subprocess
import tempfile
import time

print('| Width × height | Full buffer | Stream buffer | Full ms | Stream ms |')
print('|---|---:|---:|---:|---:|')
for n in (512, 2048, 4096):
    with tempfile.TemporaryFile() as f:
        f.write(f'P5\n{n} {n}\n255\n'.encode())
        f.write(bytes(range(256))*(n*n//256))
        timings = {'full': [], 'stream': []}
        for trial in range(8):
            for mode in (['full','stream'] if trial%2 else ['stream','full']):
                f.seek(0)
                start = time.perf_counter()
                result = subprocess.run(['./thumb',mode],stdin=f,check=True,
                    stdout=subprocess.DEVNULL if trial else subprocess.PIPE)
                if trial:
                    timings[mode].append((time.perf_counter()-start)*1000)
                elif mode == 'stream':
                    reference = result.stdout
                elif result.stdout != reference:
                    raise ValueError('output mismatch')
        full, stream = map(statistics.median, timings.values())
        print(f'| {n} × {n} | {n*n:,} B | {2*n:,} B | {full:.2f} | {stream:.2f} |')
