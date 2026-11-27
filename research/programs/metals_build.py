# metals_build.py — builds the 18:00->17:00 ET day grids + ATR for gold/silver. usage: python3 metals_build.py DATA_DIR
import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from metals_sim import *
import pickle, os
G=build('xauusd'); A=build('xagusd')
pickle.dump((G,A),open(f'{S}/built.pkl','wb'))
