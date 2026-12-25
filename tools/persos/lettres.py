"""polices (OFL) pour les affiches, cartes et photographies"""
import glob, os
from PIL import ImageFont
import os
D = os.environ['POLICES'] + '/'  # paquets npm @fontsource/… téléchargés et décompressés
def pol(nom, s, g=400):
    f = glob.glob(f'{D}fontsource-{nom}-5*/package/files/{nom}-latin-{g}-normal.woff2')[0]; return ImageFont.truetype(f, int(s))
