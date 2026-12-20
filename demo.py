import argparse
from channel import Channel
from simulator import scenario, simulate

parser = argparse.ArgumentParser()
parser.add_argument("--group",type=int,choices=range(1,9),default=1)
parser.add_argument("--seed",type=int,default=42)
parser.add_argument("--size",type=int,default=100)
parser.add_argument("--trace",action="store_true")
args = parser.parse_args()
for mode in ("random","round_robin","least_load","custom"):
    channel=Channel()
    try:
        print(mode,simulate(channel,scenario(args.group,args.seed,args.size),mode,args.trace))
    finally:
        channel.close()
