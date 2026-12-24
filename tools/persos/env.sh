# Chemins pour fabriquer les personnages (Python avec bpy 5.3, numpy, scipy et Pillow).
#   MH  : données « mpfb2 » de MakeHuman, CC0 (dans le paquet PyPI anny 0.6.2 : anny/data/mpfb2)
#   NPM : cibles et peaux de MakeHuman (paquet npm makehuman-data 0.0.2 : public/data)
#   OUT : dossier de sortie, à copier ensuite dans mdl/
W=${PERSO_W:?mettre dans PERSO_W un dossier de travail}; export MH=${MH:-$W/anny/data/mpfb2} NPM=${NPM:-$W/package/public/data} SHOTS=${SHOTS:-$W/apercus} OUT=${OUT:-$W/mdl}; PY=${PY:-python3}; mkdir -p $OUT $SHOTS
