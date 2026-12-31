"""How churches look that have no model of their own: {map id: what differs from the general rule in monuments.church()}.
Seen on freely licensed photos (Wikimedia Commons), none of which is used itself; heights and colours are read off by eye.
  n towers   st style of the nave (b baroque or classical, g gothic, r romanesque, m modern)   T height with the spire   s width of the tower   H height of the walls
  cap top of the tower: b onion, g needle, n plain point, q steep four-sided, t the same with corner turrets, r low four-sided, f flat, d round, s gabled
  side place of the tower for somebody before the front: 0 middle, 1 / -1 left / right corner, 2 / -2 beside the nave   back how far behind the front, 0 to 1
  dome (radius, height of its cross over the ground) over the middle of the church   portico columns before the front
  col walls, trim edges, cap_col top of the tower, rc roof"""
BRICK, YELLOW, STONE, GREY, WHITE, CREAM, OCHRE = (.60, .36, .27), (.80, .66, .44), (.70, .66, .57), (.62, .60, .56), (.88, .87, .83), (.88, .82, .68), (.85, .69, .42)
TILES, SLATES, COPPER, BROWN, ZINC = (.52, .27, .18), (.30, .30, .30), (.36, .54, .46), (.33, .22, .16), (.52, .54, .55)
LOOK = {
    261898378: dict(n=1, st='g', T=42, s=4.6, cap='g', col=WHITE, cap_col=COPPER),      # German Reformed, Hold utca
    254457353: dict(n=0, st='b', H=16., dome=(10.5, 51), portico=1, col=WHITE, trim=WHITE, cap_col=(.42, .44, .45), rc=(.42, .44, .45)),      # Our Lady of the Hungarians, Rezső tér
    254495340: dict(n=1, st='b', T=43, s=7., cap='n', col=(.88, .78, .52), cap_col=SLATES),      # Church of Remembrance, near Nagyvárad tér
    261030985: dict(n=1, st='r', T=19, s=5.2, side=1, cap='f', col=(.72, .68, .60), trim=(.60, .50, .42)),      # Baptists, Nap utca
    256262213: dict(n=1, st='g', T=49, s=7.2, cap='t', col=(.46, .30, .24), trim=(.62, .52, .42), cap_col=(.42, .27, .22)),      # St Thérèse, Józsefváros
    124147627: dict(n=2, st='r', T=45, cap='q', col=BRICK, trim=(.80, .74, .60), cap_col=BRICK, rc=(.40, .33, .28)),      # St Michael, Babér utca
    246153313: dict(n=1, st='g', T=39, s=7.6, cap='f', H=11., col=BRICK, trim=YELLOW, cap_col=YELLOW, rc=(.38, .34, .31)),      # Holy Spirit, Herminamező; its spire is missing in reality too
    348318933: dict(n=1, st='b', T=31, s=5., cap='q', col=WHITE, cap_col=(.45, .55, .54), rc=TILES),      # Sacred Heart, Csillaghegy
    373716093: dict(n=1, st='r', T=23, s=8., cap='q', H=10., col=(.74, .70, .60), trim=(.80, .77, .69), cap_col=(.30, .35, .32), rc=(.42, .22, .17)),      # Sacred Heart, Kispest
    120258050: dict(n=1, st='r', T=27, s=4.8, side=1, cap='r', H=9., col=(.68, .65, .56), trim=(.60, .44, .34), cap_col=(.46, .32, .24), rc=TILES),      # St Stephen, Újpest-Kertváros
    268334009: dict(n=0, st='m', H=8.5, col=WHITE),      # Reformed, Pasarét
    11327422: dict(n=0, st='m', H=9., col=(.58, .43, .34), trim=(.50, .37, .29)),      # Reformed, Káposztásmegyer; the wooden belfry stands apart
    32804672: dict(n=1, st='m', T=19, s=3.6, cap='q', H=6., col=WHITE, cap_col=BROWN, rc=BROWN),      # St Gerard, Bartók Béla út
    693963441: dict(n=1, st='m', T=17, s=5.5, side=0, cap='r', col=WHITE, cap_col=SLATES, rc=SLATES),      # Baptists, Pesterzsébet
    261637541: dict(n=2, st='r', T=36, cap='q', H=13., col=(.56, .50, .42), trim=(.64, .57, .47), cap_col=(.34, .46, .40), rc=BROWN),      # Holy Cross, Üllői út
    280794788: dict(n=1, st='m', T=30, s=5.2, side=1, cap='q', H=9., col=(.70, .62, .40), trim=(.62, .54, .34), cap_col=(.62, .64, .60), rc=BROWN),      # Reformed, Zugló
    165436826: dict(n=1, st='b', T=27, s=4.6, col=YELLOW, trim=WHITE, rc=TILES),      # St Joseph, Békásmegyer
    373882575: dict(n=1, st='m', T=11, s=2.6, side=0, back=.5, cap='f', H=4.2, col=WHITE, rc=TILES),      # St Margaret, Rákospalota
    288238325: dict(n=1, st='g', T=29, s=4.4, cap='n', H=9., col=WHITE, cap_col=(.55, .58, .58), rc=(.50, .30, .24)),      # St Stephen, Budatétény
    328473820: dict(n=0, st='m', H=6., col=WHITE, trim=(.42, .30, .20), rc=(.44, .30, .24)),      # Sacred Heart, Széphalom
    373882573: dict(n=0, st='m', H=5., col=WHITE, rc=(.36, .37, .38)),      # St Elizabeth, Rákoscsaba-Újtelep
    256539415: dict(n=1, st='b', T=31, s=5., col=YELLOW, trim=WHITE, cap_col=(.52, .54, .53)),      # St Roch, Rákóczi út
    256934084: dict(n=1, st='g', T=27, s=4.2, cap='f', col=(.74, .69, .58), trim=(.80, .76, .66)),      # Hermina chapel
    252848731: dict(n=1, st='b', T=18, s=3.6, cap='q', H=7., col=WHITE, cap_col=SLATES, rc=TILES),      # Our Lady of Kő, Kaszásdűlő
    319757241: dict(n=1, st='g', T=19, s=4.6, cap='f', H=6.5, col=(.80, .78, .72), trim=(.70, .68, .62), rc=(.46, .28, .22)),      # Lutheran, Rákosliget
    202859675: dict(n=0, st='m', H=5.5, col=WHITE),      # Baptists, Cinkota
    166167079: dict(n=1, st='b', T=21, s=3.6, cap='n', H=6., col=WHITE, trim=(.80, .54, .36), cap_col=(.56, .60, .62), rc=(.30, .30, .30)),      # Ascension, Kerepesi út cemetery
    217100817: dict(n=1, st='b', T=24, s=4., cap='b', H=7., col=(.86, .77, .50), trim=WHITE, cap_col=(.28, .22, .20), rc=TILES),      # Holy Trinity, Rákospalota
    249200822: dict(n=1, st='g', T=29, s=4.6, cap='n', H=8.5, col=BRICK, trim=(.80, .72, .56), cap_col=(.78, .80, .80), rc=(.42, .30, .24)),      # Sacred Heart, Újpest
    287689199: dict(n=0, st='m', H=3.6, col=WHITE, rc=(.44, .30, .22)),      # St Stephen, Adyliget
    250845421: dict(n=2, st='b', T=11, cap='r', H=6., col=(.84, .81, .74), cap_col=TILES, rc=TILES),      # chapel on Ferenc-halom
    1451136460: dict(n=1, st='m', T=23, s=6., side=0, cap='q', H=4., col=WHITE, cap_col=SLATES, rc=SLATES),      # Church of Togetherness, Pesterzsébet
    4105064: dict(n=0, st='m', H=8.2, col=(.80, .78, .73), trim=(.64, .58, .48), rc=(.45, .29, .23)),      # Sacred Heart, Budafok
    876386741: dict(n=1, st='m', T=27, s=4.2, side=1, back=.5, cap='q', H=8.5, col=WHITE, cap_col=(.42, .42, .40), rc=(.40, .29, .24)),      # Reformed, Wekerle estate
    166823140: dict(n=1, st='b', T=31, s=5.2, cap='b', H=10., col=(.86, .77, .50), trim=(.90, .86, .72), cap_col=(.22, .36, .31), rc=(.54, .26, .22)),      # St Thérèse, Rákoshegy
    34167608: dict(n=1, st='m', T=22, s=5., side=1, back=.8, cap='f', H=11., col=WHITE, trim=(.70, .65, .57), rc=TILES),      # St Michael, Albertfalva
    197565162: dict(n=1, st='b', T=27, s=6., side=-1, cap='b', H=8.4, col=(.84, .73, .42), trim=WHITE, cap_col=(.40, .47, .30), rc=(.42, .42, .42)),      # Lutheran, Csepel
    194940413: dict(n=1, st='r', T=0, col=(.50, .39, .29), trim=(.72, .68, .60)),      # St Stephen, Zugló: brick; the tower is a guess
    137837999: dict(n=1, st='r', T=40, s=7.4, cap='g', H=12., col=(.34, .33, .29), trim=(.52, .50, .44), cap_col=(.48, .23, .19), rc=(.40, .24, .20)),      # Advent church, dark stone and a red spire
    374948523: dict(n=1, st='b', T=19, s=3.2, cap='n', H=5.5, col=WHITE, cap_col=(.40, .48, .52), rc=TILES),      # Reformed, Rákosliget
    569724708: dict(n=1, st='r', T=30, s=5., cap='n', H=8.5, col=WHITE, cap_col=(.28, .46, .38), rc=(.42, .40, .36)),      # Reformed, middle of Csepel
    128839828: dict(n=1, st='g', T=50, s=7.4, cap='t', H=13., col=(.37, .27, .21), trim=(.66, .50, .28), cap_col=(.38, .29, .24), rc=(.36, .28, .23)),      # St Ladislaus, Angyalföld
    372523591: dict(n=1, st='m', T=31, s=4.6, cap='f', H=7.5, col=WHITE, trim=(.72, .70, .66), rc=(.47, .27, .21)),      # Our Lady of Hungarians, 1996
    874873230: dict(n=1, st='m', T=33, s=5.2, cap='n', H=8.5, col=(.56, .44, .32), trim=(.62, .52, .40), cap_col=(.36, .50, .42), rc=(.42, .30, .24)),      # Lutheran, Rákosmente
    155711130: dict(n=0, st='m', H=8.5, col=(.85, .80, .74), trim=(.74, .52, .30), rc=TILES),      # St Elisabeth, XVIII
    126581536: dict(n=1, st='m', T=35, s=4.4, side=-2, cap='n', H=10., col=(.70, .64, .52), trim=(.60, .54, .44), cap_col=(.52, .46, .38), rc=(.50, .36, .27)),      # St Stephen, Újpest
    373882561: dict(n=0, st='m', H=7., col=WHITE, trim=(.62, .38, .26), rc=(.60, .36, .24)),      # St George, Kőbánya
    373716089: dict(n=1, st='b', T=18, s=4., side=-1, cap='d', H=7.5, col=(.85, .77, .59), trim=(.80, .58, .32), cap_col=(.45, .52, .55), rc=(.42, .32, .27)),      # St Ladislaus, Pestszentlőrinc
    251576789: dict(n=1, st='m', T=29, s=5., side=-1, cap='g', H=10., col=(.70, .66, .58), trim=(.38, .36, .33), cap_col=(.28, .27, .28), rc=(.42, .30, .25)),      # Lutheran, Óbuda
    373716087: dict(n=2, st='r', T=28, s=4.8, cap='g', H=10., col=WHITE, trim=WHITE, cap_col=(.66, .70, .70), rc=(.48, .55, .50)),      # St Louis, Pesterzsébet
    130101969: dict(n=1, st='b', T=29, s=5., cap='d', H=9., col=(.64, .60, .52), trim=(.70, .66, .58), cap_col=(.42, .45, .44), rc=(.44, .38, .33)),      # Lutheran, Angyalföld
    373882556: dict(n=1, st='b', T=29, s=5., cap='b', H=9., col=(.86, .77, .50), trim=WHITE, cap_col=(.28, .24, .22), rc=(.42, .24, .17)),      # St John of Nepomuk, Rákoscsaba
    251986441: dict(n=0, st='g', H=10., col=(.42, .32, .26), trim=(.56, .46, .36), rc=(.36, .34, .33)),      # St Gerard chapel, XI
    40723249: dict(n=1, st='m', T=26, s=4.4, side=1, cap='s', H=9., col=(.86, .80, .60), trim=WHITE, cap_col=(.40, .30, .25), rc=(.42, .31, .25)),      # St Joseph, Újpest
    391891267: dict(n=1, st='g', T=27, s=3.8, side=-1, cap='g', H=7., col=WHITE, trim=WHITE, cap_col=(.36, .36, .38), rc=(.42, .42, .42)),      # Lutheran, Pesterzsébet
    391891264: dict(n=1, st='m', T=17, s=3.2, side=-1, cap='n', H=6., col=WHITE, cap_col=(.25, .25, .26), rc=TILES),      # Reformed, Pesterzsébet
    261477128: dict(n=0, st='r', H=14., col=BRICK, trim=(.80, .74, .60), rc=(.44, .30, .24)),      # St Peter Canisius, Ferencváros
    177378637: dict(n=1, st='g', T=44, s=6.4, cap='t', H=9., col=BRICK, trim=WHITE, cap_col=(.36, .36, .38), rc=(.42, .30, .25)),      # Reformed, Rákospalota
    248980003: dict(n=1, st='r', T=18, s=2.6, side=-1, back=.3, cap='n', H=9., col=(.87, .83, .66), trim=WHITE, cap_col=(.30, .30, .31), rc=(.46, .32, .25)),      # Assumption, Újpest
    106278410: dict(n=1, st='r', T=26, s=4.2, cap='n', H=9., col=BRICK, trim=(.76, .66, .50), cap_col=(.66, .62, .56), rc=(.40, .30, .25)),      # Patronage of Mary, VII
    822809924: dict(n=0, st='m', H=6.5, col=(.88, .86, .76), trim=(.80, .78, .68), rc=TILES),      # Lutheran, Pestszentlőrinc
    473574268: dict(n=1, st='g', T=32, s=5.2, cap='n', H=8., col=BRICK, trim=WHITE, cap_col=(.76, .78, .80), rc=(.44, .30, .24)),      # Reformed, Rákoscsaba
    126229935: dict(n=0, st='m', H=9., col=WHITE, trim=(.78, .78, .76), rc=(.30, .34, .42)),      # St Martin of Tours, XIII
    683415275: dict(n=1, st='m', T=24, s=4.6, cap='g', H=7., col=(.80, .74, .60), trim=(.72, .66, .54), cap_col=(.22, .26, .26), rc=(.58, .32, .27)),      # Lutheran, Rákoskeresztúr
    315396360: dict(n=1, st='g', T=30, s=4.2, cap='n', H=8.5, col=(.86, .84, .78), trim=WHITE, cap_col=(.45, .46, .47), rc=(.42, .32, .27)),      # St Ladislaus, Svábhegy
    375916802: dict(n=1, st='r', T=24, s=4.6, cap='n', H=7.5, col=WHITE, trim=WHITE, cap_col=(.46, .47, .46), rc=(.36, .30, .26)),      # Risen Christ, Kőbánya
    47069559: dict(n=1, st='m', T=15, s=2.6, cap='f', H=5., col=(.60, .32, .20), trim=(.46, .24, .16), rc=TILES),      # House of Reconciliation, III
    373637032: dict(n=2, st='b', T=14, s=3., cap='q', H=6.5, col=(.86, .83, .68), trim=(.80, .70, .46), cap_col=(.50, .26, .18), rc=TILES),      # St Sabina, XI
    316168964: dict(n=0, st='m', H=3.5, col=BRICK, trim=(.70, .46, .36), rc=TILES),      # chapel of Our Lady, XII
    129103854: dict(n=0, st='r', H=6., col=(.62, .58, .50), trim=(.60, .40, .32), rc=(.42, .26, .22)),      # medieval chapel, II
    226711874: dict(n=1, st='b', T=11, s=1.7, cap='b', H=4.5, col=(.86, .80, .58), trim=(.74, .66, .48), cap_col=(.22, .22, .22), rc=(.46, .28, .20)),      # chapel in Szépvölgyi út
    1136154748: dict(n=1, st='r', T=9, s=1.3, cap='s', H=4.2, col=STONE, trim=STONE, cap_col=STONE, rc=GREY),      # Wolf mausoleum, Budafok
}
