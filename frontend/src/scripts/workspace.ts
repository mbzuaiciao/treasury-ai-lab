// Display selection only. All financial values, permissions and scores are exported offline.
const currency = document.querySelector<HTMLSelectElement>('#currency-filter')!;
currency.addEventListener('change', () => {
  document.querySelectorAll<HTMLElement>('[data-currency]').forEach(row => {
    row.hidden = currency.value !== 'all' && row.dataset.currency !== currency.value;
  });
});

const scenario = document.querySelector<HTMLSelectElement>('#scenario-select')!;
scenario.addEventListener('change', () => {
  document.querySelectorAll<HTMLElement>('[data-scenario]').forEach(panel => {
    panel.hidden = panel.dataset.scenario !== scenario.value;
  });
});
document.querySelectorAll<HTMLElement>('[data-scenario]').forEach(panel => {
  panel.querySelectorAll<HTMLButtonElement>('[data-candidate]').forEach(button => {
    button.addEventListener('click', () => {
      const index = button.dataset.candidate;
      panel.querySelectorAll<HTMLButtonElement>('[data-candidate]').forEach(b => b.setAttribute('aria-pressed', String(b === button)));
      panel.querySelectorAll<HTMLElement>('[data-candidate-detail]').forEach(detail => { detail.hidden = detail.dataset.candidateDetail !== index; });
      panel.querySelectorAll<SVGElement>('[data-point]').forEach(point => { point.toggleAttribute('hidden', point.dataset.point !== index); });
    });
  });
});

const policy = document.querySelector<HTMLSelectElement>('#case-select')!;
const updatePolicy = () => {
  const arm = document.querySelector<HTMLInputElement>('input[name="arm"]:checked')!.value;
  document.querySelectorAll<HTMLElement>('[data-policy-case]').forEach(panel => {
    panel.hidden = panel.dataset.policyCase !== policy.value || panel.dataset.arm !== arm;
  });
  document.querySelector('#policy-status')!.textContent = `${policy.selectedOptions[0].textContent}, ${arm} archived answer selected.`;
};
policy.addEventListener('change', updatePolicy);
document.querySelectorAll('input[name="arm"]').forEach(input => input.addEventListener('change', updatePolicy));
document.querySelector<HTMLInputElement>('#hypothetical-toggle')!.addEventListener('change', event => {
  const mode = (event.target as HTMLInputElement).checked ? 'hypothetical' : 'frozen';
  document.querySelectorAll<HTMLElement>('[data-audit-mode]').forEach(panel => { panel.hidden = panel.dataset.auditMode !== mode; });
});
