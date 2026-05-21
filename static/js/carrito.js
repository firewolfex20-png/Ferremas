let carrito = []

let total = 0

function agregarCarrito(nombre, precio) {

    const productoExistente =

        carrito.find(
            p => p.nombre === nombre
        )
    if (productoExistente) {
        productoExistente.cantidad += 1
    } else {

        carrito.push({
            nombre: nombre,
            precio: precio,
            cantidad: 1
        })
    }

    renderCarrito()
}

function eliminarProducto(index) {
    carrito.splice(index, 1)
    renderCarrito()
}

function renderCarrito() {
    const carritoItems =
        document.getElementById(
            'carrito-items'
        )

    carritoItems.innerHTML = ''
    total = 0
    carrito.forEach((producto, index) => {

        total +=
            producto.precio
            *
            producto.cantidad
        carritoItems.innerHTML += `
        <div class="carrito-item">

            <h3>
            ${producto.nombre}
            x${producto.cantidad}
            </h3>

            <p>
            $${(
                producto.precio
                *
                producto.cantidad
            ).toLocaleString()}
            </p>

            <button class="btn-eliminar"
            onclick="eliminarProducto(
            ${index}
            )">
            Eliminar
            </button>

        </div>
        `
    })

    document.getElementById(
        'total'
    ).innerText =
        total.toLocaleString()
}

async function pagarCarrito() {

    if (carrito.length === 0) {
        alert('El carrito está vacío')
        return
    }

    await fetch('/guardar-pedido', {

        method: 'POST',

        headers: {
            'Content-Type': 'application/json'
        },

        body: JSON.stringify({

            cliente: 'Cliente Web',

            carrito: carrito,

            total: total

        })

    })

    const respuesta = await fetch('/crear-pago', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            total: total
        })
    })

    const datos = await respuesta.json()

    if (datos.url && datos.token) {
        window.location.href = datos.url + '?token_ws=' + datos.token
    } else {
        alert('Error al crear pago')
    }
}

async function cargarIndicadores() {

    try {

        const respuesta =
            await fetch('/api/indicadores')

        const datos =
            await respuesta.json()

        document.getElementById(
            'indicadores-dropdown'
        ).innerHTML = `

        <strong>UF:</strong>
        $${datos.uf}
        <br><br>

        <strong>Dólar:</strong>
        $${datos.dolar}
        <br><br>

        <strong>Euro:</strong>
        $${datos.euro}
        <br><br>

        <strong>UTM:</strong>
        $${datos.utm}

        `

    } catch {

        document.getElementById(
            'indicadores-dropdown'
        ).innerHTML =
            'Error cargando indicadores'
    }
}

cargarIndicadores()