"""Revision step: turn OSM objects tagged amenity=hospital into hospital SITES and refresh district access metrics.
1) drop objects whose name marks primary care or a non-inpatient unit (FAP, medpunkt, GSV/FTB, family-medicine centre, polyclinic,
   dentistry, morgue, X-ray, pharmacy); 2) merge the remaining points that lie within 500 m of each other (departments of one
   hospital campus mapped separately); 3) drop sites outside Kyrgyzstan (the OSM extract reaches into Uzbekistan, Tajikistan and
Kazakhstan, and women cannot normally use those hospitals); 4) add the Toguz-Toro territorial hospital in Kazarman, missing from OSM (GeoNames 1528005).
Outputs: osm_kgz_hospital_sites.csv and updated kgz_district_dataset_2024.csv/.geojson (raw OSM values kept in *_osm_raw columns)."""
import sys, json; sys.path.insert(0, 'code')
from access import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
P_ = f'{D}/processed'
EXCL = r'ФАП|фап|ФТБ|ГСВ|[Мм]едпункт|семейной медицины|ЦСМ|[Пп]оликлиник|[Сс]томат|[Мм]орг|[Рр]ентген|[Аа]птек'
f = pd.read_csv(f'{P_}/osm_kgz_health_facilities.csv')
h = f[f.category == 'hospital'].copy(); h['excluded'] = h.name.fillna('').str.contains(EXCL)
k = h[~h.excluded].reset_index(drop=True)
P = np.radians(k[['lat', 'lon']].values)
nb = BallTree(P, metric='haversine').query_radius(P, r=0.5 / 6371.0088)
r = np.concatenate([[i] * len(j) for i, j in enumerate(nb)]); c = np.concatenate(nb)
_, k['site'] = connected_components(coo_matrix((np.ones(len(r)), (r, c)), shape=(len(k), len(k))), directed=False)
sites = k.groupby('site').agg(lon=('lon', 'mean'), lat=('lat', 'mean'), n_osm_points=('osm_id', 'size'),
                              maternity_tag=('maternity', lambda s: bool(s.astype(str).str.lower().eq('true').any())),
                              names=('name', lambda s: '; '.join(sorted(set(s.dropna()))))).reset_index(drop=True)
sites['source'] = 'OpenStreetMap 2026-11-22'
kg_poly = gpd.read_file(f'{D}/raw/boundaries/KGZ-ADM1.geojson').union_all().buffer(0)
inside = gpd.GeoSeries(gpd.points_from_xy(sites.lon, sites.lat), crs=4326).within(kg_poly).values
n_merged, n_foreign, pts_foreign = len(sites), int((~inside).sum()), int(sites.n_osm_points[~inside].sum())
sites[~inside].to_csv(f'{P_}/osm_hospital_sites_outside_kgz.csv', index=False)   # kept only for a sensitivity analysis
sites = sites[inside].reset_index(drop=True)
sites.loc[len(sites)] = [74.02828, 41.40452, 0, False, 'Toguz-Toro territorial hospital, Kazarman', 'added: GeoNames 1528005 (absent from OSM)']
sites.insert(0, 'site_id', range(1, len(sites) + 1))
sites.to_csv(f'{P_}/osm_kgz_hospital_sites.csv', index=False)
pd.DataFrame({'step': ['objects tagged hospital', 'excluded by name (primary care / non-inpatient)', 'kept points', 'sites after 500 m merge',
                       f'removed: sites outside Kyrgyzstan ({pts_foreign} OSM points)', 'added (Kazarman)', 'hospital sites used'],
              'n': [len(h), int(h.excluded.sum()), len(k), n_merged, n_foreign, 1, len(sites)]}).to_csv('results/rev_hospital_cleaning.csv', index=False)

gj = gpd.read_file(f'{P_}/kgz_district_dataset_2024.geojson'); csv = pd.read_csv(f'{P_}/kgz_district_dataset_2024.csv')
cells = cells_with_district(grid(), gj); cells['d'] = nearest_km(cells, sites)
m = district_metrics(cells, 'd').set_index('shapeName')
gs = gpd.GeoDataFrame(sites, geometry=gpd.points_from_xy(sites.lon, sites.lat), crs=4326)
ns = gpd.sjoin(gs, gj[['shapeName', 'geometry']], predicate='within').groupby('shapeName').size()
for df in (gj, csv):
    for col in ['n_facilities', 'n_hospital', 'hospitals_per_100k_wra', 'wra_mean_dist_hospital_km', 'wra_pct_over_10km_hospital', 'wra_pct_over_30km_hospital']:
        if col + '_osm_raw' not in df: df[col + '_osm_raw'] = df[col]
    n = df.shapeName.map(ns).fillna(0).astype(int)
    df['n_facilities'] = df.n_facilities_osm_raw - df.n_hospital_osm_raw + n
    df['n_hospital'] = n
    df['hospitals_per_100k_wra'] = (1e5 * n / df.wra_2024).round(3)
    df['wra_mean_dist_hospital_km'] = df.shapeName.map(m.mean_km).round(3)
    df['wra_pct_over_10km_hospital'] = df.shapeName.map(m.pct10).round(3)
    df['wra_pct_over_30km_hospital'] = df.shapeName.map(m.pct30).round(3)
csv.to_csv(f'{P_}/kgz_district_dataset_2024.csv', index=False)
gj.to_file(f'{P_}/kgz_district_dataset_2024.geojson', driver='GeoJSON')
print(pd.read_csv('results/rev_hospital_cleaning.csv').to_string(index=False))
print(csv[['shapeName','n_hospital_osm_raw','n_hospital','wra_mean_dist_hospital_km_osm_raw','wra_mean_dist_hospital_km','wra_pct_over_30km_hospital']].sort_values('wra_pct_over_30km_hospital',ascending=False).head(8).to_string())
