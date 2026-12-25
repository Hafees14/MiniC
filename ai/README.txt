AI-written MiniC lexer and parser (Python 3.9+, no libraries)

Run from the folder that contains ai/:

  python ai/main.py tokens FILE.mc
  python ai/main.py parse FILE.mc

Run the tests:

  python tests/run_tests.py --cmd "python ai/main.py" tests/cases tests/mine
