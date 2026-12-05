import axe from "axe-core";

/** Devuelve las violaciones de accesibilidad (WCAG 2.x A/AA) del contenedor. */
export async function axeViolations(container: Element): Promise<axe.Result[]> {
  const results = await axe.run(container, {
    runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"] },
    rules: { "color-contrast": { enabled: false } }, // jsdom no calcula estilos reales
  });
  return results.violations;
}
