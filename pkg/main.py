"""Entry point.  python main.py  -> GUI    python main.py --test -> tests"""
import sys

if __name__ == "__main__":
    if "--test" in sys.argv:
        from tests import run_tests
        run_tests()
    else:
        from gui import run_gui
        run_gui()
