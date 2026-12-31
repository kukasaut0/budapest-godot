"""The 100 most common car models in Hungary -> assets/budapest/cars_hu.json (how often each 3D model stands in the streets). Run by hand after a change.
Real: cars on the road by make on 31 Dec 2025 (KSH, table 24.1.1.25, 4 374 763 in all). Nobody publishes numbers by model, so the share of a model within its make
is an estimate (new registrations of 2023-2026 by Datahouse, lists of used cars sold, how long a model was made). Where there is no free 3D model of a car, the most similar one stands for it."""
import json
from pathlib import Path
STOCK = dict(Opel=476394, Volkswagen=434544, Suzuki=420537, Ford=349828, Toyota=302277, Skoda=256536, Renault=209858, BMW=164240, Mercedes=160494, Audi=154391, Peugeot=143490, Kia=123555, Fiat=113723, Honda=103238, Hyundai=102745, Citroen=101034, Nissan=93662, Mazda=88379, Dacia=77913, Seat=75145, Volvo=71008, Chevrolet=45945, Mitsubishi=43280, Daewoo=35271, Lada=15130, Trabant=7687)
# model, share of the make, 3D models that stand for it
MODELS = dict(
    Opel=[('Astra', .42, 'i30 felicia'), ('Corsa', .20, 'clio punto'), ('Zafira', .11, 'scenic'), ('Vectra', .09, 'passat'), ('Meriva', .06, 'scenic'), ('Insignia', .05, 'kiri10')],
    Volkswagen=[('Golf', .33, 'i30 felicia'), ('Passat', .22, 'passat'), ('Polo', .14, 'micra clio'), ('Touran', .06, 'scenic'), ('Tiguan', .06, 'tucson'), ('Sharan', .035, 'scenic'), ('Bora', .025, 'passat'), ('Caddy', .025, 'van')],
    Suzuki=[('Swift', .42, 'micra clio'), ('Vitara', .17, 'vitara'), ('S-Cross', .09, 'vitara'), ('SX4', .07, 'vitara'), ('Wagon R', .07, 'micra'), ('Ignis', .06, 'micra')],
    Ford=[('Focus', .37, 'i30'), ('Mondeo', .16, 'passat kiri10'), ('Fiesta', .15, 'clio'), ('C-Max', .08, 'scenic'), ('Kuga', .06, 'tucson'), ('Fusion', .04, 'clio'), ('Galaxy', .035, 'scenic'), ('S-Max', .03, 'scenic')],
    Toyota=[('Corolla', .27, 'logan kiri10'), ('Yaris', .23, 'clio micra'), ('Avensis', .11, 'passat'), ('Auris', .11, 'i30'), ('RAV4', .07, 'tucson'), ('C-HR', .06, 'tucson'), ('Aygo', .04, 'micra'), ('Yaris Cross', .03, 'vitara')],
    Skoda=[('Octavia', .41, 'passat a4'), ('Fabia', .30, 'clio'), ('Superb', .09, 'passat'), ('Felicia', .035, 'felicia'), ('Rapid', .03, 'logan'), ('Kodiaq', .03, 'tucson')],
    Renault=[('Megane', .29, 'i30'), ('Clio', .21, 'clio'), ('Thalia', .11, 'logan'), ('Scenic', .11, 'scenic'), ('Laguna', .06, 'passat'), ('Kangoo', .04, 'van'), ('Captur', .04, 'vitara')],
    BMW=[('3', .42, 'bmw3'), ('5', .22, 'bmw3'), ('1', .11, 'i30'), ('X5', .07, 'tucson'), ('X3', .06, 'tucson')],
    Mercedes=[('C', .24, 'bmw3'), ('E', .19, 'bmw3'), ('A', .11, 'i30'), ('B', .08, 'scenic'), ('Vito', .05, 'van')],
    Audi=[('A4', .31, 'a4'), ('A6', .19, 'a4 passat'), ('A3', .18, 'i30'), ('Q5', .05, 'tucson')],
    Peugeot=[('206', .19, 'clio'), ('307', .15, 'i30'), ('308', .12, 'i30'), ('207', .11, 'clio'), ('407', .055, 'kiri10'), ('208', .055, 'clio')],
    Kia=[('Ceed', .36, 'i30'), ('Sportage', .17, 'tucson'), ('Rio', .11, 'clio'), ('Picanto', .08, 'micra')],
    Fiat=[('Punto', .32, 'punto milano'), ('Panda', .12, 'micra'), ('500', .08, 'micra'), ('Stilo', .06, 'milano'), ('Tipo', .06, 'logan')],
    Honda=[('Civic', .42, 'i30 kiri86'), ('CR-V', .21, 'tucson'), ('Jazz', .14, 'clio'), ('Accord', .10, 'passat')],
    Hyundai=[('i30', .20, 'i30'), ('Tucson', .17, 'tucson'), ('i20', .14, 'clio'), ('Getz', .13, 'micra')],
    Citroen=[('C3', .17, 'micra'), ('C4', .14, 'i30'), ('C5', .13, 'passat'), ('Xsara', .11, 'felicia'), ('Berlingo', .11, 'van')],
    Nissan=[('Qashqai', .27, 'tucson'), ('Micra', .16, 'micra'), ('Almera', .16, 'felicia'), ('Juke', .08, 'vitara'), ('X-Trail', .08, 'duster')],
    Mazda=[('3', .27, 'i30'), ('6', .26, 'kiri10'), ('CX-5', .12, 'tucson')],
    Dacia=[('Duster', .38, 'duster'), ('Logan', .25, 'logan'), ('Sandero', .19, 'clio')],
    Seat=[('Ibiza', .33, 'punto clio'), ('Leon', .32, 'i30'), ('Toledo', .09, 'logan')],
    Volvo=[('V70', .14, 'a4'), ('S40', .13, 'bmw3'), ('XC60', .12, 'tucson')], Chevrolet=[('Aveo', .24, 'logan'), ('Cruze', .15, 'kiri10')], Mitsubishi=[('Lancer', .18, 'logan'), ('Outlander', .15, 'tucson')],
    Daewoo=[('Matiz', .38, 'micra'), ('Lanos', .22, 'felicia')], Lada=[('2107', .60, 'kiri86')], Trabant=[('601', .95, 'trabant')])
CLASS = dict(car='passat a4 bmw3 logan kiri10 kiri86 scenic', hatch='i30 clio punto milano micra felicia trabant vitara duster tucson')      # streets.py: length of the place
VANS = dict(van=.34, c_ducato=.32, c_sprinter=.24, c_lorry=.10)      # a guess

if __name__ == '__main__':
    rows = sorted(((m, n, STOCK[m]*s, k.split()) for m, l in MODELS.items() for n, s, k in l), key=lambda r: -r[2]); keep = rows[:99]+[r for r in rows[99:] if r[0] == 'Trabant']; w = {}
    for m, n, c, k in keep:
        for x in k: w[x] = w.get(x, 0)+c/len(k)
    out = {c: {'c_'+x: round(w[x]) for x in l.split()} for c, l in CLASS.items()}; out['van'] = VANS; out['hatch']['c_i30'] = round(out['hatch']['c_i30']*.75)      # its share is spread a little, or every fourth car looks the same
    out['models'] = [[f'{m} {n}', round(c, -2), k] for m, n, c, k in keep]; Path(__file__).resolve().parents[2].joinpath('assets/budapest/cars_hu.json').write_text(json.dumps(out, indent=0))
    print(len(rows), 'rows,', len(keep), 'kept, cover', round(sum(r[2] for r in keep)/4374763*100), '% of all cars')
    for c in CLASS: t = sum(out[c].values()); print(c, {k: f'{v/t:.0%}' for k, v in out[c].items()})
    print(' | '.join(f'{i+1} {m} {n} {c/1000:.0f}k' for i, (m, n, c, k) in enumerate(keep)))
