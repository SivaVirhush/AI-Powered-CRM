import { createContext, useContext, useEffect, useId, useRef, useState } from 'react';
import { CheckCircle2, ChevronLeft, ChevronRight, CircleAlert, Inbox, LoaderCircle, X } from 'lucide-react';

import { api, errorText } from './api';
import { label } from './config';

export function useApi(path, params = {}) {
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(Boolean(path));
  const [revision, setRevision] = useState(0);
  const serialized = JSON.stringify(params);
  const key = path + serialized;

  useEffect(() => {
    if (!path) return;
    const controller = new AbortController();
    setLoading(true);
    setError('');
    api.get(path, { params: JSON.parse(serialized), signal: controller.signal })
      .then(response => { if (!controller.signal.aborted) setResult({ key, data: response.data }); })
      .catch(failure => { if (!controller.signal.aborted) setError(errorText(failure)); })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, [path, serialized, key, revision]);

  return { data: result?.key === key ? result.data : null, error, loading, refresh: () => setRevision(value => value + 1) };
}

export function Feedback({ error, loading, retry, empty }) {
  if (loading) return <div className="feedback" role="status"><LoaderCircle size={22} className="spinner" />Loading…</div>;
  if (error) return <div className="feedback" role="alert"><CircleAlert size={23} /><p>{error}</p>{retry && <button className="button" onClick={retry}>Try again</button>}</div>;
  return empty ? <div className="feedback"><Inbox size={25} /><p>{empty}</p></div> : null;
}

export function Heading({ title, subtitle, children }) {
  return <div className="page-heading"><div><h1>{title}</h1>{subtitle && <p>{subtitle}</p>}</div>{children && <div className="heading-actions">{children}</div>}</div>;
}

export function Badge({ value, text }) {
  const val = typeof value === 'boolean' ? (value ? 'active' : 'inactive') : value;
  return val ? <span className={'badge badge-' + val}><i />{text || label(val)}</span> : <span className="muted">—</span>;
}

export function Pager({ page, total, size, onChange }) {
  const pages = Math.max(1, Math.ceil(total / size));
  return <div className="pager"><span>{total ? (page - 1) * size + 1 : 0}–{Math.min(page * size, total)} of {total}</span>
    <div><button className="icon-button" disabled={page <= 1} onClick={() => onChange(page - 1)} aria-label="Previous page"><ChevronLeft size={18} /></button>
      <button className="icon-button" disabled={page >= pages} onClick={() => onChange(page + 1)} aria-label="Next page"><ChevronRight size={18} /></button></div></div>;
}

const ToastContext = createContext(() => {});
export function ToastProvider({ children }) {
  const [toast, setToast] = useState(null);
  useEffect(() => {
    if (!toast) return;
    const timer = setTimeout(() => setToast(null), 4400);
    return () => clearTimeout(timer);
  }, [toast]);
  return <ToastContext.Provider value={message => setToast({ message })}>{children}
    {toast && <div className="toast" role="status"><CheckCircle2 size={19} />{toast.message}<button className="icon-button" aria-label="Dismiss notification" onClick={() => setToast(null)}><X size={16} /></button></div>}
  </ToastContext.Provider>;
}
export const useToast = () => useContext(ToastContext);

export function Modal({ title, close, children }) {
  const dialog = useRef(null);
  const titleId = useId();
  useEffect(() => {
    const element = dialog.current;
    element.showModal();
    return () => element.close();
  }, []);
  return <dialog ref={dialog} className="dialog" aria-labelledby={titleId} onCancel={event => { event.preventDefault(); close(); }}>
    <div className="dialog-heading"><h2 id={titleId}>{title}</h2><button className="icon-button" type="button" onClick={close} aria-label="Close dialog"><X size={21} /></button></div>
    {children}
  </dialog>;
}
