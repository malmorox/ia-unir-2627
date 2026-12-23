"use strict";

const $ = (id) => document.getElementById(id);

const contenido = $("contenido");
const formEmpleado = $("form-empleado");
const formContrato = $("form-contrato");

let idEditado = null; // null: el formulario de empleado es de alta
let idElegido = null; // empleado cuyos contratos se están viendo

/* ---------- API y errores ---------- */

const CAMPOS = {
  nombre: ["Nombre", "escribe el nombre."],
  email: ["Email", "escribe una dirección válida, como ana@example.com."],
  cargo: ["Cargo", "elige uno de la lista."],
  activo: ["Activo", "tiene que ser sí o no."],
  tipo: ["Tipo", "elige uno de la lista."],
  fecha_inicio: ["Fecha de inicio", "escribe una fecha válida."],
  fecha_fin: ["Fecha de fin", "escribe una fecha válida."],
  salario_anual: ["Salario anual", "escribe un número."],
};

class ErrorApi extends Error {
  constructor(mensaje, campos = []) {
    super(mensaje);
    this.campos = campos;
  }
}

function traducirError(estado, cuerpo) {
  const detalle = cuerpo?.detail;
  if (typeof detalle === "string" && estado < 500) {
    return new ErrorApi(detalle);
  }
  if (Array.isArray(detalle)) {
    const campos = [];
    const frases = detalle.map(({ loc, msg }) => {
      const campo = loc.at(-1);
      if (Object.hasOwn(CAMPOS, campo)) {
        campos.push(campo);
        return CAMPOS[campo].join(": ");
      }
      // Los mensajes propios de la API llegan en español tras este prefijo.
      return msg.startsWith("Value error, ")
        ? msg.replace("Value error, ", "")
        : "La API ha rechazado los datos enviados.";
    });
    return new ErrorApi(frases.join(" "), campos);
  }
  return new ErrorApi(`La API ha fallado (error ${estado}). Vuelve a intentarlo.`);
}

async function api(ruta, metodo = "GET", datos = undefined) {
  let respuesta;
  try {
    respuesta = await fetch(ruta, {
      method: metodo,
      headers: datos ? { "Content-Type": "application/json" } : {},
      body: JSON.stringify(datos),
      signal: AbortSignal.timeout(10000),
    });
  } catch {
    throw new ErrorApi("La API no responde. Comprueba que está en marcha.");
  }
  // Un error 500 no devuelve JSON.
  const cuerpo = await respuesta.json().catch(() => null);
  if (respuesta.ok && cuerpo !== null) {
    return cuerpo;
  }
  throw traducirError(respuesta.status, cuerpo);
}

function textoDeError(error) {
  if (error instanceof ErrorApi) {
    return error.message;
  }
  console.error(error);
  return "Ha ocurrido un error inesperado en la página.";
}

function avisar(texto, esError = false) {
  $("aviso").textContent = texto;
  $("aviso").classList.toggle("error", esError);
}

function limpiarErrores(formulario) {
  for (const campo of formulario.querySelectorAll("[aria-invalid]")) {
    campo.removeAttribute("aria-invalid");
  }
  for (const error of formulario.querySelectorAll(".error-campo")) {
    error.textContent = "";
  }
}

/** Señala los campos rechazados y devuelve el primero. */
function marcarErrores(formulario, campos) {
  const controles = campos
    .map((campo) => [campo, formulario.elements[campo]])
    .filter(([, control]) => control);
  for (const [campo, control] of controles) {
    control.setAttribute("aria-invalid", "true");
    $(`error-${control.id}`).textContent = CAMPOS[campo].join(": ");
  }
  return controles[0]?.[1];
}

/**
 * Ejecuta una operación con la página bloqueada, para que no se crucen dos, y
 * avisa si falla. La operación puede devolver el elemento que recibe el foco;
 * si no, vuelve a donde estaba, aunque la lista se haya pintado de nuevo.
 */
async function operar(operacion, formulario = null) {
  const idFoco = document.activeElement?.id;
  let destino;
  avisar("");
  if (formulario) {
    limpiarErrores(formulario);
  }
  contenido.inert = true;
  try {
    destino = await operacion();
  } catch (error) {
    avisar(textoDeError(error), true);
    if (formulario && error.campos) {
      destino = marcarErrores(formulario, error.campos);
    }
  } finally {
    contenido.inert = false;
  }
  if (destino) {
    destino.focus();
  } else if (idFoco) {
    ($(idFoco) ?? $("titulo-empleados")).focus({ preventScroll: true });
  }
}

/* ---------- Listas ---------- */

// "turno" descarta las respuestas que llegan cuando ya se ha pedido otra cosa.
const listaEmpleados = { nombre: "empleados", crearFila: filaEmpleado, turno: 0 };
const listaContratos = { nombre: "contratos", crearFila: filaContrato, turno: 0 };

/** Pide una lista y la pinta. Devuelve sus elementos, o null si ha fallado. */
async function cargarLista(lista, ruta, textoVacio) {
  const turno = ++lista.turno;
  let elementos = null;
  let mensaje = "";
  try {
    elementos = await api(ruta);
    mensaje = elementos.length ? "" : textoVacio;
  } catch (error) {
    mensaje = `No se ha podido cargar la lista. ${textoDeError(error)}`;
  }
  if (turno === lista.turno) {
    pintarLista(lista, elementos ?? [], mensaje, elementos === null);
  }
  return elementos;
}

function pintarLista(lista, elementos, mensaje, esError = false) {
  $(`filas-${lista.nombre}`).replaceChildren(...elementos.map(lista.crearFila));
  $(`tabla-${lista.nombre}`).hidden = elementos.length === 0;
  $(`mensaje-${lista.nombre}`).textContent = mensaje;
  $(`mensaje-${lista.nombre}`).classList.toggle("error", esError);
}

function cargarEmpleados() {
  const filtros = new URLSearchParams();
  for (const filtro of ["cargo", "activo"]) {
    const valor = $(`filtro-${filtro}`).value;
    if (valor) {
      filtros.set(filtro, valor);
    }
  }
  return cargarLista(
    listaEmpleados,
    `/empleados?${filtros}`,
    filtros.size ? "Ningún empleado cumple los filtros." : "Todavía no hay empleados.",
  );
}

function cargarContratos() {
  const vencidos = $("filtro-vencidos").checked;
  return cargarLista(
    listaContratos,
    `/empleados/${idElegido}/contratos${vencidos ? "?vencidos=true" : ""}`,
    vencidos ? "No tiene contratos vencidos." : "Todavía no tiene contratos.",
  );
}

/** Texto que se añade al aviso si los filtros ocultan lo que se ha guardado. */
function notaSiNoSeVe(elementos, clave, id) {
  const oculto = elementos && !elementos.some((elemento) => elemento[clave] === id);
  return oculto ? " No aparece en la lista por los filtros puestos." : "";
}

function crearCelda(etiqueta, contenidoCelda, clase = "") {
  const celda = document.createElement("td");
  celda.dataset.etiqueta = etiqueta;
  const interior = document.createElement("div");
  interior.className = clase;
  interior.append(contenidoCelda); // append trata las cadenas como texto
  celda.append(interior);
  return celda;
}

function crearBoton(accion, texto, empleado, alPulsar) {
  const boton = document.createElement("button");
  boton.type = "button";
  boton.id = `${accion}-${empleado.id}`;
  boton.textContent = texto;
  boton.setAttribute("aria-label", `${texto}: ${nombreVisible(empleado)}`);
  boton.addEventListener("click", alPulsar);
  return boton;
}

// La API admite nombres vacíos.
function nombreVisible(empleado) {
  return empleado.nombre.trim() || `empleado ${empleado.id}`;
}

function filaEmpleado(empleado) {
  const botones = document.createElement("div");
  botones.className = "botones";
  botones.append(
    crearBoton("contratos", "Contratos", empleado, () => abrirContratos(empleado)),
    crearBoton("editar", "Editar", empleado, () => editarEmpleado(empleado.id)),
  );
  if (empleado.activo) {
    const baja = crearBoton("baja", "Dar de baja", empleado, () => darDeBaja(empleado));
    baja.className = "peligro";
    botones.append(baja);
  }

  const fila = document.createElement("tr");
  fila.dataset.id = empleado.id;
  fila.classList.toggle("elegida", empleado.id === idElegido);
  fila.append(
    crearCelda("Id", String(empleado.id)),
    crearCelda("Nombre", empleado.nombre),
    crearCelda("Email", empleado.email),
    crearCelda("Cargo", empleado.cargo, "mayuscula"),
    crearCelda("Estado", empleado.activo ? "Activo" : "De baja"),
    crearCelda("Acciones", botones),
  );
  return fila;
}

function filaContrato(contrato) {
  const fila = document.createElement("tr");
  fila.append(
    crearCelda("Id", String(contrato.id_contrato)),
    crearCelda("Tipo", contrato.tipo, "mayuscula"),
    crearCelda("Inicio", formatearFecha(contrato.fecha_inicio)),
    crearCelda("Fin", contrato.fecha_fin ? formatearFecha(contrato.fecha_fin) : "Sin fecha de fin"),
    crearCelda("Salario anual", formatoSalario.format(contrato.salario_anual)),
  );
  return fila;
}

const formatoSalario = new Intl.NumberFormat("es-ES", {
  maximumFractionDigits: 2,
  useGrouping: "always",
});

// Sin pasar por Date: la zona horaria podría cambiar el día.
function formatearFecha(fecha) {
  return fecha.split("-").reverse().join("/");
}

/* ---------- Empleados ---------- */

/** Prepara el formulario para editar un empleado o, sin él, para un alta. */
function prepararFormulario(empleado = null) {
  const campos = formEmpleado.elements;
  formEmpleado.reset();
  limpiarErrores(formEmpleado);
  idEditado = empleado?.id ?? null;
  if (empleado) {
    campos.nombre.value = empleado.nombre;
    campos.email.value = empleado.email;
    campos.cargo.value = empleado.cargo;
    campos.activo.checked = empleado.activo;
  }
  $("titulo-formulario").textContent = empleado
    ? `Editar empleado ${empleado.id}`
    : "Nuevo empleado";
  $("guardar-empleado").textContent = empleado ? "Guardar cambios" : "Crear empleado";
  $("cancelar-edicion").hidden = !empleado;
}

function editarEmpleado(id) {
  return operar(async () => {
    prepararFormulario(await api(`/empleados/${id}`));
    return formEmpleado.elements.nombre;
  });
}

function guardarEmpleado() {
  return operar(async () => {
    const campos = formEmpleado.elements;
    const datos = {
      nombre: campos.nombre.value,
      email: campos.email.value,
      cargo: campos.cargo.value,
      activo: campos.activo.checked,
    };
    const esAlta = idEditado === null;
    const empleado = esAlta
      ? await api("/empleados", "POST", datos)
      : await api(`/empleados/${idEditado}`, "PUT", datos);
    prepararFormulario();
    if (empleado.id === idElegido) {
      ponerTituloContratos(empleado);
    }
    const lista = await cargarEmpleados();
    avisar(
      `${esAlta ? "Empleado creado" : "Cambios guardados"}: ${nombreVisible(empleado)}.` +
        notaSiNoSeVe(lista, "id", empleado.id),
    );
  }, formEmpleado);
}

function darDeBaja(empleado) {
  const nombre = nombreVisible(empleado);
  if (!confirm(`¿Dar de baja a ${nombre}? Podrás reactivarlo editándolo.`)) {
    return;
  }
  operar(async () => {
    await api(`/empleados/${empleado.id}`, "DELETE");
    if (empleado.id === idEditado) {
      // Si no, al guardar la edición abierta se reactivaría sin querer.
      formEmpleado.elements.activo.checked = false;
    }
    await cargarEmpleados();
    avisar(`Baja registrada: ${nombre}.`);
  });
}

/* ---------- Contratos ---------- */

function ponerTituloContratos(empleado) {
  $("titulo-contratos").textContent = `Contratos de ${nombreVisible(empleado)}`;
}

function prepararFormularioContrato() {
  formContrato.reset();
  limpiarErrores(formContrato);
  ajustarFechaFin();
}

/** La fecha de fin solo existe en los contratos temporales y de prácticas. */
function ajustarFechaFin() {
  const { tipo, fecha_fin: fechaFin } = formContrato.elements;
  const conFin = tipo.value === "temporal" || tipo.value === "prácticas";
  $("grupo-fecha-fin").hidden = !conFin;
  fechaFin.required = conFin;
  if (!conFin) {
    fechaFin.value = "";
  }
}

function abrirContratos(empleado) {
  return operar(async () => {
    if (empleado.id !== idElegido) {
      idElegido = empleado.id;
      $("filtro-vencidos").checked = false;
      prepararFormularioContrato();
      pintarLista(listaContratos, [], "Cargando…");
      for (const fila of $("filas-empleados").children) {
        fila.classList.toggle("elegida", fila.dataset.id === String(idElegido));
      }
    }
    ponerTituloContratos(empleado);
    $("contratos").hidden = false;
    await cargarContratos();
    return $("titulo-contratos");
  });
}

function guardarContrato() {
  return operar(async () => {
    const campos = formContrato.elements;
    const datos = {
      tipo: campos.tipo.value,
      fecha_inicio: campos.fecha_inicio.value,
      salario_anual: Number(campos.salario_anual.value),
    };
    if (campos.fecha_fin.required) {
      datos.fecha_fin = campos.fecha_fin.value;
    }
    const contrato = await api(`/empleados/${idElegido}/contratos`, "POST", datos);
    prepararFormularioContrato();
    const lista = await cargarContratos();
    avisar(
      `Contrato ${contrato.id_contrato} registrado.` +
        notaSiNoSeVe(lista, "id_contrato", contrato.id_contrato),
    );
  }, formContrato);
}

/* ---------- Inicio ---------- */

$("filtro-cargo").addEventListener("change", cargarEmpleados);
$("filtro-activo").addEventListener("change", cargarEmpleados);
$("filtro-vencidos").addEventListener("change", cargarContratos);
formContrato.elements.tipo.addEventListener("change", ajustarFechaFin);

formEmpleado.addEventListener("submit", (evento) => {
  evento.preventDefault();
  guardarEmpleado();
});
formContrato.addEventListener("submit", (evento) => {
  evento.preventDefault();
  guardarContrato();
});
$("cancelar-edicion").addEventListener("click", () => {
  avisar("");
  prepararFormulario();
  formEmpleado.elements.nombre.focus();
});

cargarEmpleados();
