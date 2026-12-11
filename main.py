"""Bomb Beach entry point. Supports frozen one-file executables."""
import os, sys
from pathlib import Path

def main():
    import argparse
    p=argparse.ArgumentParser(description='Bomb Beach')
    p.add_argument('--smoke',action='store_true',help='Run a short automated render check')
    p.add_argument('--arena',action='store_true')
    p.add_argument('--screenshot')
    args=p.parse_args()
    if args.smoke:
        os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy')
    from core.app import App
    root=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parent))
    app=App(root)
    if args.arena:app.new_match();app.match.countdown=0
    app.run(12 if args.smoke else None,args.screenshot)
if __name__=='__main__':main()
