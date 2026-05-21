from flask import Flask, render_template, request, redirect, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
import requests
from transbank.webpay.webpay_plus.transaction import Transaction
from transbank.common.options import WebpayOptions
from transbank.common.integration_type import IntegrationType
import random

COMMERCE_CODE = "597055555532"
API_KEY = "579B532A7440BB0C9079DED94D31EA1615BACEB56610332264630D42D0A36B1C"

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

UPLOAD_FOLDER = 'static/productos'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


class Producto(db.Model):

    __tablename__ = 'productos'

    id = db.Column(db.Integer, primary_key=True)

    nombre = db.Column(db.String(100))

    precio = db.Column(db.Integer)

    stock = db.Column(db.Integer)

    imagen = db.Column(db.String(255))

class Usuario(db.Model):

    __tablename__ = 'usuarios'

    id = db.Column(
    db.Integer,
    primary_key=True
    )

    nombre = db.Column(
    db.String(100)
    )

    correo = db.Column(
    db.String(100),
    unique=True
    )

    password = db.Column(
    db.String(255)
    )

    rol = db.Column(
    db.String(50)
    )
    tipo_cliente = db.Column(db.String(50))
    

class Pedido(db.Model):

    __tablename__ = 'pedidos'

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    cliente = db.Column(
        db.String(100)
    )

    producto = db.Column(
        db.String(100)
    )

    cantidad = db.Column(
        db.Integer
    )

    total = db.Column(
        db.Integer
    )

    estado = db.Column(
        db.String(50)
    )    

def navbar_cliente():

    return '''

    <div class="navbar">

        <img src="/static/img/logo1.jpg">

        <h2 class="titulo-navbar">
        Catálogo Cliente Ferremas
        </h2>

        <div class="nav-links">

            <div class="dropdown">

                <button class="boton dropdown-toggle"

                type="button"

                data-bs-toggle="dropdown"

                style="
                width:auto;
                padding:10px 20px;
                margin:0;
                ">

                Indicadores

                </button>

                <ul class="dropdown-menu p-3"
                style="min-width:250px;">

                     <li id="indicadores-dropdown">

                         Cargando...

                     </li>

                 </ul>

            </div>
            <a href="/activar-especial">
            Maestro/Pyme
            </a>
            <a href="/login-form">
            Cerrar Sesión
            </a>

        </div>

    </div>

    '''
@app.route('/registro-form')
def registro_form():
    return render_template('registro.html')

@app.route('/login-form')
def login_form():

    return render_template(
    'login.html'
    )

@app.route('/cliente-panel')
def cliente_panel():

    productos = Producto.query.all()

    cards = ''

    for producto in productos:

        cards += f'''

        <div class="producto-card">

            <img src="/static/productos/{producto.imagen}">

            <div class="producto-info">

                <h2>{producto.nombre}</h2>

                <p class="precio">

                ${producto.precio:,.0f}

                </p>

                <p class="stock">

                Stock disponible:
                {producto.stock}

                </p>

                <button class="boton"

                onclick="agregarCarrito(
                '{producto.nombre}',
                {producto.precio}
                )">

                Agregar al carrito

                </button>

            </div>

        </div>

        '''

    return render_template(

        'cliente.html',

        navbar=navbar_cliente(),

        cards=cards

    )

@app.route('/login', methods=['POST'])
def login():

    correo = request.form['correo']
    password = request.form['password']

    usuario = Usuario.query.filter_by(
        correo=correo
    ).first()

    if usuario and check_password_hash(usuario.password, password):

        if usuario.rol == 'administrador':
            return redirect('/admin-panel')

        if usuario.rol == 'cliente':
            return redirect('/cliente-panel')

        if usuario.rol == 'vendedor':
            return redirect('/vendedor-panel')

        if usuario.rol == 'bodeguero':
            return redirect('/bodeguero-panel')

    return redirect('/login-form')

@app.route('/registro-web', methods=['POST'])
def registro_web():

    nuevo_usuario = Usuario(
    nombre=nombre,
    correo=correo,
    password=password_encriptada,
    rol='cliente',
    tipo_cliente='normal'
    )
    nombre = request.form['nombre']
    correo = request.form['correo']
    password = request.form['password']
    rol = 'cliente'

    usuario_existente = Usuario.query.filter_by(correo=correo).first()

    if usuario_existente:
        return redirect('/registro-form')

    password_encriptada = generate_password_hash(password)

    nuevo_usuario = Usuario(
        nombre=nombre,
        correo=correo,
        password=password_encriptada,
        rol=rol
    )

    db.session.add(nuevo_usuario)
    db.session.commit()

    return redirect('/login-form')

@app.route('/admin-panel')
def admin_panel():

    productos = Producto.query.all()

    cards = ''

    for producto in productos:

        cards += f'''

        <div class="producto-card">

            <img src="/static/productos/{producto.imagen}">

            <div class="producto-info">

                <h2>{producto.nombre}</h2>

                <p class="precio">

                ${producto.precio:,.0f}

                </p>

                <p class="stock">

                Stock:
                {producto.stock}

                </p>

                <a href="/editar-producto-form/{producto.id}" class="boton">
                Editar
                </a>

            </div>

        </div>

        '''

    return render_template(
        'admin.html',
        cards=cards
    )

@app.route('/agregar-producto-form')
def agregar_producto_form():
    return render_template('agregar_producto.html')


@app.route('/agregar-producto-web', methods=['POST'])
def agregar_producto_web():

    nombre = request.form['nombre']
    precio = int(request.form['precio'])
    stock = int(request.form['stock'])

    archivo = request.files['imagen']
    nombre_imagen = secure_filename(archivo.filename)

    if nombre_imagen:
        archivo.save(os.path.join(UPLOAD_FOLDER, nombre_imagen))

    nuevo_producto = Producto(
        nombre=nombre,
        precio=precio,
        stock=stock,
        imagen=nombre_imagen
    )

    db.session.add(nuevo_producto)
    db.session.commit()

    return redirect('/admin-panel')

@app.route('/editar-producto-form/<int:id>')
def editar_producto_form(id):

    producto = Producto.query.get(id)

    if producto is None:
        return redirect('/admin-panel')

    return render_template(
        'editar_producto.html',
        producto=producto
    )


@app.route('/editar-producto-web/<int:id>', methods=['POST'])
def editar_producto_web(id):

    producto = Producto.query.get(id)

    if producto is None:
        return redirect('/admin-panel')

    producto.nombre = request.form['nombre']
    producto.precio = int(request.form['precio'])
    producto.stock = int(request.form['stock'])

    archivo = request.files['imagen']

    if archivo and archivo.filename != '':
        nombre_imagen = secure_filename(archivo.filename)
        archivo.save(os.path.join(UPLOAD_FOLDER, nombre_imagen))
        producto.imagen = nombre_imagen

    db.session.commit()

    return redirect('/admin-panel')


@app.route('/eliminar-producto-web/<int:id>')
def eliminar_producto_web(id):

    producto = Producto.query.get(id)

    if producto is None:
        return redirect('/admin-panel')

    db.session.delete(producto)
    db.session.commit()

    return redirect('/admin-panel')

@app.route('/indicadores')
def indicadores():

    try:
        respuesta = requests.get(
            'https://mindicador.cl/api',
            timeout=5
        )

        datos = respuesta.json()

        indicadores_lista = [
            ('UF', datos['uf']['valor']),
            ('Dólar observado', datos['dolar']['valor']),
            ('Euro', datos['euro']['valor']),
            ('UTM', datos['utm']['valor'])
        ]

        cards = ''

        for nombre, valor in indicadores_lista:

            cards += f'''
            <div class="producto-card">
                <div class="producto-info">
                    <h2>{nombre}</h2>
                    <p class="precio">${valor}</p>
                    <p class="stock">Fuente externa: mindicador.cl</p>
                </div>
            </div>
            '''

    except Exception:

        cards = '''
        <div class="producto-card">
            <div class="producto-info">
                <h2>Error al cargar indicadores</h2>
                <p class="stock">No se pudo conectar con la API externa.</p>
            </div>
        </div>
        '''

    return render_template(
        'indicadores.html',
        cards=cards
    )

@app.route('/crear-admin-form')
def crear_admin_form():
    return render_template('crear_admin.html')


@app.route('/crear-usuario-web', methods=['POST'])
def crear_usuario_web():

    nombre = request.form['nombre']
    correo = request.form['correo']
    password = request.form['password']
    rol = request.form['rol']

    usuario_existente = Usuario.query.filter_by(correo=correo).first()

    if usuario_existente:
        return redirect('/crear-usuario-form')

    password_encriptada = generate_password_hash(password)

    nuevo_usuario = Usuario(
        nombre=nombre,
        correo=correo,
        password=password_encriptada,
        rol=rol
    )

    db.session.add(nuevo_usuario)
    db.session.commit()

    return redirect('/admin-panel')

@app.route('/vendedor-panel')
def vendedor_panel():

    pedidos = Pedido.query.all()

    cards = ''

    for pedido in pedidos:

        cards += f'''

        <div class="producto-card">

            <div class="producto-info">

                <h2>
                {pedido.producto}
                </h2>

                <p class="precio">
                ${pedido.total:,.0f}
                </p>

                <p class="stock">

                Cliente:
                {pedido.cliente}

                </p>

                <p class="stock">

                Cantidad:
                {pedido.cantidad}

                </p>

                <p class="stock">

                Estado:
                {pedido.estado}

                </p>

                {
                f'''

                <a href="/aprobar-pedido/{pedido.id}"
                class="boton">

                Aprobar

                </a>

                <a href="/rechazar-pedido/{pedido.id}"
                class="btn-eliminar">

                Rechazar

                </a>

                '''
                if pedido.estado == 'Pendiente'
                else ''
                }

                {
                    f'''

                    <a href="/enviar-bodega/{pedido.id}"
                    class="boton">

                    Enviar a Bodega

                    </a>

                    '''
                    if pedido.estado == 'Aprobado'
                    else ''
                }

            </div>

        </div>

        '''

    return render_template(
        'vendedor.html',
        cards=cards
    )


@app.route('/bodeguero-panel')
def bodeguero_panel():

    pedidos = Pedido.query.filter_by(
        estado='En preparación'
    ).all()

    cards = ''

    for pedido in pedidos:

        cards += f'''
        <div class="producto-card">
            <div class="producto-info">

                <h2>{pedido.producto}</h2>

                <p class="precio">
                ${pedido.total:,.0f}
                </p>

                <p class="stock">
                Cliente: {pedido.cliente}
                </p>

                <p class="stock">
                Cantidad: {pedido.cantidad}
                </p>

                <p class="stock">
                Estado: {pedido.estado}
                </p>

                <a href="/entregar-pedido/{pedido.id}" class="boton">
                Marcar como entregado
                </a>

            </div>
        </div>
        '''

    return render_template(
        'bodeguero.html',
        cards=cards
    )

@app.route('/api/indicadores')
def api_indicadores():

    respuesta = requests.get(
        'https://mindicador.cl/api'
    )

    datos = respuesta.json()

    return {
        'uf': datos['uf']['valor'],
        'dolar': datos['dolar']['valor'],
        'euro': datos['euro']['valor'],
        'utm': datos['utm']['valor']
    }

@app.route('/crear-pago', methods=['POST'])
def crear_pago():

    data = request.get_json()
    monto = int(data['total'])

    buy_order = f"O-{random.randint(10000, 99999)}"
    session_id = f"S-{random.randint(10000, 99999)}"
    return_url = "http://127.0.0.1:5000/retorno-pago"

    try:
        transaction = Transaction.build_for_integration(
            commerce_code=COMMERCE_CODE,
            api_key=API_KEY
        )

        response = transaction.create(
            buy_order=buy_order,
            session_id=session_id,
            amount=monto,
            return_url=return_url
        )

        return {
            'url': response['url'],
            'token': response['token']
        }

    except Exception as e:
        return {
            'error': str(e)
        }, 400


@app.route('/retorno-pago', methods=['GET', 'POST'])
def retorno_pago():

    token = request.args.get('token_ws') or request.form.get('token_ws')

    if not token:
        return "Pago cancelado o sin token"

    try:
        transaction = Transaction.build_for_integration(
            commerce_code=COMMERCE_CODE,
            api_key=API_KEY
        )

        response = transaction.commit(token=token)

        if response['status'] == 'AUTHORIZED':
            return f"""
            <h1>¡Pago Exitoso!</h1>
            <p><strong>Orden de Compra:</strong> {response['buy_order']}</p>
            <p><strong>Monto:</strong> ${response['amount']}</p>
            <p><strong>Código de Autorización:</strong> {response['authorization_code']}</p>
            <p><strong>Tarjeta:</strong> {response['card_detail']['card_number']}</p>
            <a href="/cliente-panel">Volver al catálogo</a>
            """

        return f"<h1>Transacción Rechazada</h1><p>Estado: {response['status']}</p>"

    except Exception as e:
        return f"<h1>Error al procesar el pago</h1><p>{str(e)}</p>"

@app.route('/guardar-pedido', methods=['POST'])
def guardar_pedido():

    data = request.get_json()

    cliente = data['cliente']
    carrito = data['carrito']
    total = data['total']

    for producto in carrito:

        nuevo_pedido = Pedido(

            cliente=cliente,

            producto=producto['nombre'],

            cantidad=producto['cantidad'],

            total=producto['precio']
            *
            producto['cantidad'],

            estado='Pendiente'

        )

        db.session.add(
        nuevo_pedido
        )

    db.session.commit()

    return jsonify({
        'mensaje':'Pedido guardado'
    })

@app.route('/aprobar-pedido/<int:id>')
def aprobar_pedido(id):

    pedido = Pedido.query.get(id)

    if pedido:

        pedido.estado = 'Aprobado'

        db.session.commit()

    return redirect('/vendedor-panel')


@app.route('/rechazar-pedido/<int:id>')
def rechazar_pedido(id):

    pedido = Pedido.query.get(id)

    if pedido:

        pedido.estado = 'Rechazado'

        db.session.commit()

    return redirect('/vendedor-panel')

@app.route('/enviar-bodega/<int:id>')
def enviar_bodega(id):

    pedido = Pedido.query.get(id)

    if pedido:

        pedido.estado = 'En preparación'

        db.session.commit()

    return redirect('/vendedor-panel')

@app.route('/entregar-pedido/<int:id>')
def entregar_pedido(id):

    pedido = Pedido.query.get(id)

    if pedido:

        pedido.estado = 'Entregado'

        db.session.commit()

    return redirect('/bodeguero-panel')

@app.route('/activar-especial')
def activar_especial():

    usuario = Usuario.query.filter_by(
        rol='cliente'
    ).first()

    if usuario:
        usuario.tipo_cliente = 'maestro_pyme'
        db.session.commit()

    return redirect('/cliente-panel')

if __name__ == '__main__':

    app.run(debug=True)