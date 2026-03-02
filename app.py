from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# --- Configuración de la Base de Datos ---
# Asegúrate de que la base de datos 'camponica_db' exista en tu MySQL
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:admin1234@localhost/camponica_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- Modelo de Datos ---
class Grano(db.Model):
    __tablename__ = 'granos'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50))
    precio_limpieza_por_quintal = db.Column(db.Numeric(10, 2))
    merma_estimada_porcentaje = db.Column(db.Numeric(5, 2))

# --- Inicialización Automática ---
with app.app_context():
    try:
        db.create_all()
        # Si la tabla está vacía, insertamos datos iniciales de prueba para León
        if not Grano.query.first():
            frijol = Grano(nombre='Frijol Rojo', precio_limpieza_por_quintal=45.00, merma_estimada_porcentaje=2.5)
            maiz = Grano(nombre='Maíz Blanco', precio_limpieza_por_quintal=30.00, merma_estimada_porcentaje=3.0)
            sorgo = Grano(nombre='Sorgo', precio_limpieza_por_quintal=25.00, merma_estimada_porcentaje=4.0)
            db.session.add_all([frijol, maiz, sorgo])
            db.session.commit()
            print(">>> Base de datos inicializada con éxito.")
    except Exception as e:
        print(f">>> Error al conectar con MySQL: {e}")

# --- Lógica de Negocio ---
def calcular_cotizacion(precio_unitario, quintales, merma_pct):
    quintales = float(quintales)
    subtotal = quintales * float(precio_unitario)
    
    # Descuento del 10% por volumen (> 100 quintales)
    descuento = 0.10 if quintales > 100 else 0
    total = subtotal * (1 - descuento)
    
    # Cálculo de salida real tras limpieza
    salida_estimada = quintales * (1 - (float(merma_pct) / 100))
    
    return round(total, 2), round(salida_estimada, 2)

# --- Rutas de la Aplicación ---

@app.route('/')
def index():
    """Carga la página principal con los granos para la calculadora."""
    try:
        granos_db = Grano.query.all()
    except:
        granos_db = []
    return render_template('index.html', granos=granos_db)

@app.route('/api/calcular', methods=['POST'])
def api_calcular():
    """Endpoint que recibe datos del JavaScript y devuelve el cálculo."""
    data = request.json
    grano = Grano.query.get(data['grano_id'])
    
    if not grano:
        return jsonify({'error': 'Grano no encontrado'}), 404
        
    total, salida = calcular_cotizacion(
        grano.precio_limpieza_por_quintal, 
        data['quintales'], 
        grano.merma_estimada_porcentaje
    )
    
    return jsonify({
        'total': total, 
        'salida_estimada': salida
    })

if __name__ == '__main__':
    # El modo debug es ideal para desarrollo
    app.run(debug=True)