export default function({ parentElement, setTriggerValue }) {
  const button = parentElement.querySelector('button');
  const status = parentElement.querySelector('.tp-status');
  const activate = () => {
    status.textContent = 'Opening your Product Analysis Studio…';
    button.disabled = true;
    setTriggerValue('action', 'start_analysis');
  };
  button.addEventListener('click', activate);
  return () => button.removeEventListener('click', activate);
}
