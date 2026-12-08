export function calcularConclusao(inicio, dias, horas, minutos) {
  const limites = [[dias, 3650], [horas, 23], [minutos, 59]];
  if (!(inicio instanceof Date) || !Number.isFinite(inicio.getTime()) ||
      limites.some(([valor, maximo]) => !Number.isInteger(valor) || valor < 0 || valor > maximo)) {
    throw new RangeError("Confira a data e a duração informadas.");
  }
  const duracao = ((dias * 24 + horas) * 60 + minutos) * 60000;
  return new Date(inicio.getTime() + duracao);
}
