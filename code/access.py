import numpy as np, pandas as pd, geopandas as gpd
from sklearn.neighbors import BallTree
D='data'
def grid():
    z=np.load(f'{D}/processed/kgz_wra_2024_1km.npz'); w=z['wra']; l,b,r,t=z['bounds']
    ny,nx=w.shape; dx=(r-l)/nx; dy=(t-b)/ny
    yy,xx=np.mgrid[0:ny,0:nx]; lon=l+(xx+0.5)*dx; lat=t-(yy+0.5)*dy
    m=np.isfinite(w)&(w>0)
    return pd.DataFrame({'lon':lon[m],'lat':lat[m],'wra':w[m]})
def cells_with_district(cells, dist):
    g=gpd.GeoDataFrame(cells,geometry=gpd.points_from_xy(cells.lon,cells.lat),crs=4326)
    j=gpd.sjoin(g,dist[['shapeName','adm1','geometry']],predicate='within',how='left')
    return pd.DataFrame(j.drop(columns=['geometry','index_right']))
def nearest_km(cells, pts):
    tree=BallTree(np.radians(pts[['lat','lon']].values),metric='haversine')
    d,_=tree.query(np.radians(cells[['lat','lon']].values),k=1)
    return d[:,0]*6371.0088
def district_metrics(c, dcol):
    g=c.dropna(subset=['shapeName']).groupby(['shapeName','adm1'])
    out=g.apply(lambda d: pd.Series({'wra':d.wra.sum(),
        'mean_km':np.average(d[dcol],weights=d.wra),
        'pct10':100*d.wra[d[dcol]>10].sum()/d.wra.sum(),
        'pct30':100*d.wra[d[dcol]>30].sum()/d.wra.sum()}))
    return out.reset_index()
def wgini(x,w):
    o=np.argsort(x); x,w=np.asarray(x)[o],np.asarray(w)[o]
    L=np.r_[0,np.cumsum(x*w)/np.sum(x*w)]; P=np.r_[0,np.cumsum(w)/np.sum(w)]
    return 1-np.sum((P[1:]-P[:-1])*(L[1:]+L[:-1]))
