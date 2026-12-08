import { calcularConclusao } from "./tempo.mjs";

const inicio = document.querySelector("#inicio");
const agora = new Date();
inicio.value = new Date(agora.getTime() - agora.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
const formatador = new Intl.DateTimeFormat("pt-BR", {
  dateStyle: "full", timeStyle: "long"
});
const formulario = document.querySelector("form");
const resultado = formulario.querySelector("output");
formulario.addEventListener("input", () => { resultado.textContent = ""; });
formulario.addEventListener("submit", evento => {
  evento.preventDefault();
  try {
    const valores = ["dias", "horas", "minutos"].map(id => document.getElementById(id).valueAsNumber);
    resultado.textContent = "Conclusão prevista em " + formatador.format(calcularConclusao(new Date(inicio.value), ...valores));
  } catch (erro) {
    resultado.textContent = erro.message;
  }
});
document.querySelector("#tema").addEventListener("click", () => {
  const raiz = document.documentElement;
  const escuro = raiz.style.colorScheme ? raiz.style.colorScheme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  raiz.style.colorScheme = escuro ? "light" : "dark";
});
