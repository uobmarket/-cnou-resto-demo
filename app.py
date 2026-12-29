from flask import Flask, request, redirect, session
from markupsafe import escape
from werkzeug.utils import secure_filename
import os
from datetime import datetime
import psycopg2
from psycopg2.extras import RealDictCursor
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "cle-cnou-demo")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
MOT_DE_PASSE_ADMIN = os.environ.get("ADMIN_PASSWORD", "cnou2026")
class Base:
    def __init__(self):
        self.conn = psycopg2.connect(os.environ["DATABASE_URL"], cursor_factory=RealDictCursor)
    def execute(self, sql, params=()):
        cur = self.conn.cursor()
        cur.execute(sql.replace("?", "%s"), params)
        return cur
    def commit(self): self.conn.commit()
    def close(self): self.conn.close()
def base(): return Base()
def init_base():
    conn = base()
    conn.execute("CREATE TABLE IF NOT EXISTS menus (id SERIAL PRIMARY KEY, titre TEXT, description TEXT, prix TEXT, moment TEXT, date_menu TEXT, photo TEXT, date_depot TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS salles (id SERIAL PRIMARY KEY, nom TEXT, type_evenement TEXT, date_libre TEXT, date_reservation TEXT, date_occupation TEXT, statut TEXT, prix TEXT, contact TEXT)")
    conn.commit(); conn.close()
init_base()
style = """<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Resto CNOU</title><link href="https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;700;800&display=swap" rel="stylesheet"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#141416"><style>*{box-sizing:border-box}body{background:#141416;color:white;font-family:'Poppins',Arial,sans-serif;text-align:center;margin:0;padding:15px;min-height:100vh}h1{font-size:32px;font-weight:800;text-shadow:0 2px 12px rgba(0,0,0,.8)}h2{text-shadow:0 2px 12px rgba(0,0,0,.8)}a{background:rgba(20,20,22,.65);color:white;padding:10px 16px;margin:4px;text-decoration:none;font-weight:600;border-radius:25px;display:inline-block;backdrop-filter:blur(6px)}.gros{display:block;background:rgba(255,122,0,.92);font-size:24px;font-weight:800;padding:28px 20px;border-radius:28px;max-width:620px;margin:20px auto}.gros2{background:rgba(20,20,22,.65);border:2px solid #ff7a00}.carte{position:relative;border-radius:28px;margin:22px auto;max-width:620px;height:540px;text-align:left;overflow:hidden;box-shadow:0 18px 40px rgba(0,0,0,.5);background:#26262a}.carte>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}.voile{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.15) 0%,rgba(0,0,0,0) 35%,rgba(0,0,0,.55) 65%,rgba(0,0,0,.92) 100%)}.txt{position:absolute;left:0;right:0;bottom:0;padding:24px}.badge{display:inline-block;background:#ff7a00;color:white;padding:7px 13px;border-radius:99px;font-weight:700;font-size:13px;text-transform:uppercase;letter-spacing:1px}.vert{background:#1a7f37}.rouge{background:#c0392b}.carte h3{font-size:38px;line-height:1.05;margin:12px 0 8px;text-transform:capitalize;text-shadow:0 2px 12px rgba(0,0,0,.6)}.details{color:#f1f1f1;font-size:17px;line-height:1.5;margin:0;text-shadow:0 1px 8px rgba(0,0,0,.7)}.prix{display:inline-block;background:white;color:#141416;font-size:23px;font-weight:800;padding:10px 20px;border-radius:99px;margin-top:16px}.supprimer{position:absolute;top:14px;right:14px;background:rgba(0,0,0,.65);color:#ff8a8a;z-index:2}.simple{background:rgba(20,20,22,.72);backdrop-filter:blur(8px);border-radius:24px;padding:22px;margin:18px auto;max-width:620px;text-align:left}.simple h3{font-size:26px;margin:10px 0}.simple p{color:#e8e8e8;line-height:1.7}input,select{background:rgba(20,20,22,.8);color:white;border:1px solid #5f6368;padding:14px 16px;border-radius:25px;margin:4px;font-family:inherit;max-width:92%;font-size:16px}button{background:#ff7a00;color:white;border:0;padding:15px 30px;border-radius:25px;cursor:pointer;font-family:inherit;font-weight:800;font-size:18px}.logo{font-size:30px;font-weight:800;text-align:left;line-height:1;text-shadow:0 2px 12px rgba(0,0,0,.8)}.logo span{color:#ff7a00}.logo small{display:block;font-size:18px;letter-spacing:3px}.entete{height:210px;max-width:900px;margin:15px auto 20px;border-radius:24px;background-size:cover;background-position:center;color:white;display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:inset 0 0 0 1000px rgba(0,0,0,.45);padding:15px}.slogan{color:#bdc1c6;font-size:14px}label{display:block;color:white;font-size:18px;font-weight:700;margin:20px auto 6px;max-width:620px;text-align:left;text-shadow:0 2px 8px rgba(0,0,0,.8)}.fond{position:fixed;inset:0;z-index:-1;overflow:hidden;background:#141416}.fond img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;animation:defile 20s infinite}.fond img:nth-child(2){animation-delay:4s}.fond img:nth-child(3){animation-delay:8s}.fond img:nth-child(4){animation-delay:12s}.fond img:nth-child(5){animation-delay:16s}.fond.fixe img{opacity:1;animation:none}@keyframes defile{0%{opacity:0;transform:scale(1)}5%{opacity:1}20%{opacity:1}25%{opacity:0;transform:scale(1.08)}100%{opacity:0}}.fond .noir{position:absolute;inset:0;background:rgba(0,0,0,.55)}</style></head><body>"""
PHOTO_RESTO = "https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=1200&q=80"
PHOTO_HORAIRES = "https://images.unsplash.com/photo-1523170335258-f5ed11844a49?auto=format&fit=crop&w=1200&q=80"
PHOTO_ANNONCES = "https://images.unsplash.com/photo-1581094794329-c8112a89af12?auto=format&fit=crop&w=1200&q=80"
DIAPO_SALLES = ["https://images.unsplash.com/photo-1519167758481-83f550bb49b3?auto=format&fit=crop&w=1200&q=80","https://images.unsplash.com/photo-1519741497674-611481863552?auto=format&fit=crop&w=1200&q=80","https://images.unsplash.com/photo-1530103862676-de8c9debad1d?auto=format&fit=crop&w=1200&q=80","https://images.unsplash.com/photo-1464366400600-7168b8af9bc3?auto=format&fit=crop&w=1200&q=80"]
DIAPO_PUBLIER = ["https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=1200&q=80","https://images.unsplash.com/photo-1519741497674-611481863552?auto=format&fit=crop&w=1200&q=80","https://images.unsplash.com/photo-1519167758481-83f550bb49b3?auto=format&fit=crop&w=1200&q=80","https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=1200&q=80","https://images.unsplash.com/photo-1530103862676-de8c9debad1d?auto=format&fit=crop&w=1200&q=80"]
PHOTOS_AUTO = [(["poulet","pintade"],"https://images.unsplash.com/photo-1598103442097-8b74394b95c6?auto=format&fit=crop&w=1200&q=80"),(["poisson","capitaine","thon","sardine"],"https://images.unsplash.com/photo-1519708227418-c8fd9a32b7a2?auto=format&fit=crop&w=1200&q=80"),(["viande","boeuf","bœuf","mouton","porc"],"https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=1200&q=80"),(["riz","attiéké","attieke","couscous"],"https://images.unsplash.com/photo-1512058564366-18510be2db19?auto=format&fit=crop&w=1200&q=80"),(["spaghetti","pâtes","pates","macaroni"],"https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?auto=format&fit=crop&w=1200&q=80"),(["banane","plantain","manioc","igname"],"https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=1200&q=80")]
def photo_auto(titre):
    t = (titre or "").lower()
    for mots, url in PHOTOS_AUTO:
        if any(mot in t for mot in mots): return url
    return PHOTO_RESTO
def fond(images): return '<div class="fond">' + "".join([f'<img src="{url}">' for url in images]) + '<div class="noir"></div></div>'
def fond_fixe(url): return f'<div class="fond fixe"><img src="{url}"><div class="noir"></div></div>'
def menu():
    liens = '<a href="/">🍽️ Menu du jour</a><a href="/annonces">📢 Annonces CNOU</a><a href="/salles">🏛️ Location de salles</a><a href="/horaires">🕐 Horaires</a>'
    if session.get("admin"): liens += '<a href="/admin">👩‍🍳 Publier</a><a href="/admin/deconnexion">🚪 Déconnexion</a>'
    return f'<div class="logo"><span>CNOU</span><small>RESTO UOB</small></div><p>{liens}</p>'
def afficher_menu(m, admin=False):
    src = f'/static/uploads/{escape(m["photo"])}' if m["photo"] else photo_auto(m["titre"] + " " + (m["description"] or ""))
    html = f'<div class="carte"><img src="{src}"><div class="voile"></div>'
    if admin: html += f'<a class="supprimer" href="/admin/supprimer/{m["id"]}">🗑 Supprimer</a>'
    html += f'<div class="txt"><span class="badge">{escape(m["moment"])} • {escape(m["date_menu"])}</span><h3>{escape(m["titre"])}</h3><p class="details">{escape(m["description"] or "")}</p><span class="prix">{escape(m["prix"] or "")} FCFA</span></div></div>'
    return html
def afficher_salle(s, admin=False):
    couleur = "vert" if s["statut"] == "Libre" else "rouge"
    html = f'<div class="simple"><span class="badge {couleur}">{escape(s["statut"] or "")}</span><h3>🏛️ {escape(s["nom"])}</h3><p><b>Pour :</b> {escape(s["type_evenement"] or "")}</p>'
    if s["date_libre"]: html += f'<p>✅ <b>Jour libre :</b> {escape(s["date_libre"])}</p>'
    if s["date_reservation"]: html += f'<p>📝 <b>Jour de réservation :</b> {escape(s["date_reservation"])}</p>'
    if s["date_occupation"]: html += f'<p>🔴 <b>Jour d\'occupation :</b> {escape(s["date_occupation"])}</p>'
    if s["prix"]: html += f'<p><b>Prix :</b> {escape(s["prix"])} FCFA</p>'
    if s["contact"]: html += f'<p><b>Contact :</b> {escape(s["contact"])}</p>'
    if admin: html += f'<p><a href="/admin/supprimer-salle/{s["id"]}">🗑 Supprimer cette salle</a></p>'
    return html + "</div>"
def connexion():
    return style + fond(DIAPO_PUBLIER) + menu() + '<h1>🔐 Espace CNOU</h1><form method="post" action="/admin"><p><input type="password" name="mot_de_passe" placeholder="Mot de passe" required></p><p><button>Entrer</button></p></form>'
@app.route("/")
def accueil():
    auj = datetime.now().strftime("%Y-%m-%d")
    conn = base(); menus = conn.execute("SELECT * FROM menus WHERE date_menu=? AND moment!='📢 Annonce CNOU' ORDER BY id DESC", (auj,)).fetchall(); autres = conn.execute("SELECT * FROM menus WHERE date_menu!=? AND moment!='📢 Annonce CNOU' ORDER BY date_menu DESC, id DESC LIMIT 10", (auj,)).fetchall(); conn.close()
    html = style + menu() + f'<div class="entete" style="background-image:url({PHOTO_RESTO})"><h1>🍽️ Resto CNOU</h1><p>Le menu du jour, directement sur ton téléphone</p></div><h2>Menu d\'aujourd\'hui</h2>'
    html += "".join([afficher_menu(m) for m in menus]) if menus else "<p>Le menu d'aujourd'hui n'est pas encore publié.</p>"
    if autres: html += "<h2>Menus des autres jours</h2>" + "".join([afficher_menu(m) for m in autres])
    return html + '<p class="slogan">Démo présentée au CNOU. Site non officiel en attente d\'autorisation.</p>'
@app.route("/annonces")
def annonces():
    conn = base(); liste = conn.execute("SELECT * FROM menus WHERE moment='📢 Annonce CNOU' ORDER BY id DESC").fetchall(); conn.close()
    return style + fond_fixe(PHOTO_ANNONCES) + menu() + "<h1>📢 Annonces CNOU</h1>" + ("".join([afficher_menu(m) for m in liste]) if liste else "<div class='simple'><p>Aucune annonce pour le moment.</p></div>")
@app.route("/salles")
def salles():
    conn = base(); liste = conn.execute("SELECT * FROM salles ORDER BY id DESC").fetchall(); conn.close()
    return style + fond(DIAPO_SALLES) + menu() + "<h1>🏛️ Location de salles</h1><p>Mariages 💍 • Anniversaires 🎂 • Cérémonies officielles 🎓</p>" + ("".join([afficher_salle(s) for s in liste]) if liste else "<p>Aucune salle publiée pour le moment.</p>")
@app.route("/horaires")
def horaires():
    return style + fond_fixe(PHOTO_HORAIRES) + menu() + "<h1>🕐 Horaires du resto</h1><div class='simple'><p><b>Midi :</b> à confirmer avec le CNOU</p><p><b>Soir :</b> à confirmer avec le CNOU</p></div>"
@app.route("/admin", methods=["GET","POST"])
def admin():
    if request.method == "POST" and "mot_de_passe" in request.form:
        if request.form["mot_de_passe"] == MOT_DE_PASSE_ADMIN: session["admin"] = True; return redirect("/admin")
        return style + menu() + "<h1>❌ Mot de passe incorrect</h1>"
    if not session.get("admin"): return connexion()
    return style + fond(DIAPO_PUBLIER) + menu() + '<h1>👩‍🍳 Publier</h1><p>Repas 🍽️ • Mariages 💍 • Salles 🏛️ • Box à louer 🛏️</p><h2>Que veux-tu publier ?</h2><a class="gros" href="/admin/plat">🍽️ Publier un plat</a><a class="gros gros2" href="/admin/salle">🏛️ Publier une salle</a><a class="gros gros2" href="/admin/plat">📢 Publier une annonce</a>'
@app.route("/admin/plat", methods=["GET","POST"])
def admin_plat():
    if not session.get("admin"): return connexion()
    if request.method == "POST":
        photo = request.files.get("photo"); nom = ""
        if photo and photo.filename:
            if photo.filename.rsplit(".",1)[-1].lower() not in ["jpg","jpeg","png","webp"]:
                return style + menu() + "<h1>❌ Seulement les images JPG, PNG ou WEBP</h1>"
            os.makedirs("static/uploads", exist_ok=True); nom = secure_filename(photo.filename); photo.save(os.path.join("static/uploads", nom))
        conn = base(); conn.execute("INSERT INTO menus (titre,description,prix,moment,date_menu,photo,date_depot) VALUES (?,?,?,?,?,?,?)", (request.form["titre"], request.form.get("description",""), request.form.get("prix",""), request.form.get("moment","Midi"), request.form.get("date_menu",""), nom, datetime.now().strftime("%d/%m/%Y à %H:%M"))); conn.commit(); conn.close(); return redirect("/")
    auj = datetime.now().strftime("%Y-%m-%d")
    conn = base(); menus = conn.execute("SELECT * FROM menus ORDER BY date_menu DESC, id DESC").fetchall(); conn.close()
    html = style + fond(DIAPO_PUBLIER) + menu() + '<p><a href="/admin">⬅ Retour aux choix</a></p><h1>🍽️ Publier un plat</h1>'
    html += f'<form method="post" enctype="multipart/form-data"><label>Nom du plat</label><input name="titre" placeholder="Ex: Poulet braisé + riz" required><label>Détails</label><input name="description" placeholder="Ex: Sauce arachide, banane plantain"><label>Prix en FCFA</label><input name="prix" placeholder="500"><label>Moment</label><select name="moment"><option>Midi</option><option>Soir</option><option>Toute la journée</option><option>📢 Annonce CNOU</option></select><label>Jour du menu</label><input type="date" name="date_menu" value="{auj}"><label>📸 Photo du plat</label><input type="file" name="photo" accept="image/*"><p><button>Publier le plat</button></p></form>'
    return html + "<h2>Plats déjà publiés</h2>" + "".join([afficher_menu(m, admin=True) for m in menus])
@app.route("/admin/salle", methods=["GET","POST"])
def admin_salle():
    if not session.get("admin"): return connexion()
    if request.method == "POST":
        conn = base(); conn.execute("INSERT INTO salles (nom,type_evenement,date_libre,date_reservation,date_occupation,statut,prix,contact) VALUES (?,?,?,?,?,?,?,?)", (request.form["nom"], request.form.get("type_evenement",""), request.form.get("date_libre",""), request.form.get("date_reservation",""), request.form.get("date_occupation",""), request.form.get("statut","Libre"), request.form.get("prix_salle",""), request.form.get("contact",""))); conn.commit(); conn.close(); return redirect("/salles")
    conn = base(); liste = conn.execute("SELECT * FROM salles ORDER BY id DESC").fetchall(); conn.close()
    html = style + fond(DIAPO_SALLES) + menu() + '<p><a href="/admin">⬅ Retour aux choix</a></p><h1>🏛️ Publier une salle</h1>'
    html += '<form method="post"><label>Nom de la salle</label><input name="nom" placeholder="Ex: Grande salle CNOU" required><label>Pour quel événement ?</label><select name="type_evenement"><option>Mariage</option><option>Anniversaire</option><option>Cérémonie officielle</option><option>Mariage, anniversaire, cérémonie officielle</option></select><label>La salle est :</label><select name="statut"><option>Libre</option><option>Réservée</option><option>Occupée</option></select><label>✅ Jour libre</label><input type="date" name="date_libre"><label>📝 Jour de réservation</label><input type="date" name="date_reservation"><label>🔴 Jour d\'occupation</label><input type="date" name="date_occupation"><label>Prix de location en FCFA</label><input name="prix_salle" placeholder="Ex: 100000"><label>Contact pour réserver</label><input name="contact" placeholder="Numéro de téléphone"><p><button>Publier la salle</button></p></form>'
    return html + "<h2>Salles déjà publiées</h2>" + "".join([afficher_salle(s, admin=True) for s in liste])
@app.route("/admin/supprimer/<int:id>")
def supprimer(id):
    if session.get("admin"):
        conn = base(); conn.execute("DELETE FROM menus WHERE id=?", (id,)); conn.commit(); conn.close()
    return redirect("/admin/plat")
@app.route("/admin/supprimer-salle/<int:id>")
def supprimer_salle(id):
    if session.get("admin"):
        conn = base(); conn.execute("DELETE FROM salles WHERE id=?", (id,)); conn.commit(); conn.close()
    return redirect("/admin/salle")
@app.route("/admin/deconnexion")
def deconnexion(): session.pop("admin", None); return redirect("/")
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5001)), debug=False)
