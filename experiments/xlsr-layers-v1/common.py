import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'speech')]
from reproduce.train import digest,save,load_corpus,weighted_fit,metrics
import numpy as np
TARGETS=('fluency','prosody')
LAYERS=(8,12,14,16,19,22,24)
BASE=Path('/home/speechtrain/interlanguage-xlsr/xlsr')
CACHE=Path('/home/speechtrain/encoder-candidates-v1/cache')

def corpus(name):return load_corpus(CACHE/name/'manifest.json')

def fit(x,y,mask,alpha=1):
 mean,scale,intercept,coefs=weighted_fit(x[mask],y[mask],np.full(mask.sum(),1/mask.sum()),[alpha],np.ones(x.shape[1]))
 return dict(coef=coefs[alpha],intercept=intercept,scaler_mean=mean,scaler_scale=scale,block_gain=np.ones(x.shape[1]))

def predict(head,x):return ((x-head['scaler_mean'])/head['scaler_scale']*head['block_gain'])@head['coef']+head['intercept']

def immutable(p,obj):
 obj=json.loads(json.dumps(obj))
 if p.exists() and json.loads(p.read_text())!=obj:raise ValueError('Protocol/input mismatch: '+str(p))
 save(p,obj)
