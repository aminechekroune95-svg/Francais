# -*- coding: utf-8 -*-
# Partition de lecture : une seule source pour l'affichage (marques de diction) et pour la voix.
#   (e)  e muet prononcé            ·  diérèse            ‿  liaison
#   [..] rejet                      >  en fin de vers = enjambement (">>" = enjambement d'une strophe à l'autre)
# Chaque strophe = liste de vers ; mètre = 12 ou 8.
POEMES = {
"ma-boheme": dict(
  titre="Ma Bohème", sous_titre="(Fantaisie)", lu_titre="Ma Bohème. Fantaisie.", debut=1,
  strophes=[
   [("Je m'en allais, les poings dans mes poch(e)s crevées ;",12),
    ("Mon pal(e)tot aussi dev(e)nait idéal ;",12),
    ("J'allais sous le ciel, Muse ! et j'étais ton féal ;",12),
    ("Oh ! là ! là ! que d'amours splendid(e)s j'ai rêvées !",12)],
   [("Mon‿uniqu(e) culotte avait‿un larg(e) trou.",12),
    ("P(e)tit-Poucet rêveur, j'égr(e)nais dans ma course >",12),
    ("[Des rim(e)s.] Mon‿auberge était‿à la Grande-Ourse.",12),
    ("Mes‿étoil(e)s‿au ciel avaient un doux frou-frou >>",12)],
   [("Et je les‿écoutais, assis au bord des routes,",12),
    ("Ces bons soirs de septembre où je sentais des gouttes >",12),
    ("[De rosée] à mon front, comme un vin de vigueur ;",12)],
   [("Où, rimant‿au milieu des‿ombr(e)s fantastiques,",12),
    ("Comm(e) des lyr(e)s, je tirais les‿élastiques >",12),
    ("De mes souliers blessés, un pied près de mon cœur !",12)],
  ]),
"cabaret-vert": dict(
  titre="Au Cabaret-Vert", sous_titre="cinq heures du soir", lu_titre="Au Cabaret-Vert, cinq heures du soir.", debut=1,
  strophes=[
   [("D(e)puis huit jours, j'avais déchiré mes bottines >",12),
    ("Aux cailloux des ch(e)mins. J'entrais à Charl(e)roi.",12),
    ("— Au Cabaret-Vert : je d(e)mandai des tartines >",12),
    ("[De beurre] et du jambon qui fût‿à moitié froid.",12)],
   [("Bienheureux, j'allongeai les jamb(e)s sous la table >",12),
    ("[Vert(e) :] je contemplai les sujets très naïfs >",12),
    ("[De la tapiss(e)rie.] — Et ce fut‿adorable,",12),
    ("Quand la fille aux tétons‿énorm(e)s, aux‿yeux vifs, >>",12)],
   [("— Cell(e)-là, ce n'est pas‿un baiser qui l'épeure ! —",12),
    ("Ri·eus(e), m'apporta des tartin(e)s de beurre,",12),
    ("Du jambon tièd(e), dans‿un plat colori·é, >>",12)],
   [("Du jambon rose et blanc parfumé d'un(e) gousse >",12),
    ("[D'ail,] — et m'emplit la chope immense, avec sa mousse >",12),
    ("Que dorait‿un rayon de soleil arriéré.",12)],
  ]),
"dormeur-du-val": dict(
  titre="Le Dormeur du val", sous_titre="", lu_titre="Le Dormeur du val.", debut=1,
  strophes=[
   [("C'est‿un trou de verdure où chante un(e) rivière,",12),
    ("Accrochant foll(e)ment aux‿herb(e)s des haillons >",12),
    ("[D'argent ;] où le soleil, de la montagn(e) fière, >",12),
    ("[Luit :] c'est‿un p(e)tit val qui mouss(e) de rayons.",12)],
   [("Un soldat jeun(e), bouche ouvert(e), têt(e) nue, >",12),
    ("Et la nuqu(e) baignant dans le frais cresson bleu, >",12),
    ("[Dort ;] il est‿étendu dans l'herb(e), sous la nue,",12),
    ("Pâl(e) dans son lit vert où la lumièr(e) pleut.",12)],
   [("Les pieds dans les glaïeuls, il dort. Souri·ant comme >",12),
    ("Sourirait‿un‿enfant malade, il fait‿un somme :",12),
    ("Natur(e), berc(e)-le chaud(e)ment : il a froid.",12)],
   [("Les parfums ne font pas frissonner sa narine ;",12),
    ("Il dort dans le soleil, la main sur sa poitrine >",12),
    ("[Tranquille.] Il a deux trous roug(e)s‿au côté droit.",12)],
  ]),
"une-charogne": dict(
  titre="Une charogne", sous_titre="vers 25 à 48", lu_titre="", debut=25,
  strophes=[
   [("Et ce mond(e) rendait‿une étrang(e) musique,",12),
    ("Comm(e) l'eau courante et le vent,",8),
    ("Ou le grain qu'un vanneur d'un mouv(e)ment rythmique >",12),
    ("Agite et tourn(e) dans son van.",8)],
   [("Les form(e)s s'effaçaient et n'étaient plus qu'un rêve,",12),
    ("Une ébauch(e) lente à v(e)nir,",8),
    ("Sur la toile oubliée, et que l'artiste achève >",12),
    ("Seul(e)ment par le souv(e)nir.",8)],
   [("Derrièr(e) les rochers un(e) chienne inqui·ète >",12),
    ("Nous r(e)gardait d'un‿œil fâché,",8),
    ("Épi·ant le moment de r(e)prendre au squelette >",12),
    ("Le morceau qu'elle avait lâché.",8)],
   [("— Et pourtant vous s(e)rez semblable à cette ordure,",12),
    ("À cette horrible infecti·on,",8),
    ("Étoil(e) de mes‿yeux, soleil de ma nature,",12),
    ("Vous, mon‿ange et ma passi·on !",8)],
   [("Oui ! tell(e) vous s(e)rez, ô la rein(e) des grâces,",12),
    ("Après les derniers sacrements,",8),
    ("Quand vous‿irez, sous l'herbe et les floraisons grasses, >",12),
    ("Moisir parmi les‿oss(e)ments.",8)],
   [("Alors, ô ma beauté ! dit(e)s‿à la vermine >",12),
    ("Qui vous mang(e)ra de baisers,",8),
    ("Que j'ai gardé la forme et l'essenc(e) divine >",12),
    ("De mes‿amours décomposés !",8)],
  ]),
}
# Réécritures imposées à la voix (testées une à une) : clé = mot ou groupe tel qu'écrit dans la partition.
VOIX = {
  "étoil(e)s‿au": "étoileu zau", "dit(e)s‿à": "diteuz à", "roug(e)s‿au": "rougeu zau",
  "Ri·eus(e)": "Riyeuseu", "tartin(e)s de beurre": "tartinneuh deu beurre",
  "têt(e) nue": "têteu nue", "Natur(e)": "Natureu", "chaud(e)ment": "chaudeumant", "mouv(e)ment": "mouveu-ment",
  "Seul(e)ment": "Seuleu-ment", "souv(e)nir": "souveunir", "r(e)prendre au": "reprendre ô", "tapiss(e)rie": "tapisseurie", "colori·é": "coloriyé", "Souri·ant": "Souriyant", "inqui·ète": "inquiyète",
  "Épi·ant": "Épiyant", "infecti·on": "infecsiyon", "passi·on": "passiyon",
}
# Liaisons en t que la voix ne fait pas toujours d'elle-même : on les force.
LIAISON_T = {"avait","était","fût","fut","dorait","rendait","Sourirait","fait","est","rimant"}
