import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, ChevronRight, CircleAlert, Edit3, Plus, Search } from 'lucide-react';

import { api, errorText } from './api';
import { collections, dateText, initials, label, stages } from './config';
import { Badge, Feedback, Heading, Modal, Pager, useApi, useToast } from './ui';

const badgeKeys = ['active', 'status', 'stage', 'temperature', 'priority'];
const numericTypes = ['assignee', 'customer', 'lead'];
const filterLabel = (key, value) => key === 'mine' ? 'Assigned to me' : key === 'active' ? (value === 'true' ? 'Active' : 'Inactive') : label(value);

function Lookup({ field, value, change, currentLabel }) {
  const [query, setQuery] = useState('');
  const isCustomer = field.type === 'customer';
  const path = isCustomer ? '/customers' : '/leads';
  const results = useApi(path, { q: query, size: 30 });
  const rows = results.error ? [] : results.data?.items || [];
  const display = row => isCustomer ? [row.name, row.company].filter(Boolean).join(' · ') : row.title;
  const match = rows.find(row => String(row.id) === String(value));
  const selected = useApi(value && !match && !currentLabel ? path + '/' + value : null);

  return <fieldset className="lookup">
    <legend>{field.title}{field.required ? ' *' : ''}</legend>
    <input type="search" aria-label={'Search for a ' + field.title.toLowerCase()} placeholder={'Search ' + field.title.toLowerCase() + 's'} value={query} onChange={e => setQuery(e.target.value)} />
    <select aria-label={field.title} required={field.required} value={value ?? ''} onChange={e => change(e.target.value)}>
      <option value="">{field.required ? 'Choose ' + field.title.toLowerCase() : 'None'}</option>
      {value && !match && <option value={value}>{currentLabel || (selected.data && display(selected.data)) || 'Record #' + value}</option>}
      {rows.map(row => <option value={row.id} key={row.id}>{display(row)}</option>)}
    </select>
    {(results.loading || results.error || !rows.length) && <small className="muted">{results.loading ? 'Searching…' : results.error || 'No matches'}</small>}
    {results.data?.total > rows.length && !results.loading && <small className="muted">Refine your search to see more results.</small>}
  </fieldset>;
}

function RecordField({ field, value, change, team, record }) {
  const assignees = useApi(field.type === 'assignee' ? '/employees/assignable' : null, { team });
  const required = field.required || (field.type === 'password' && !record?.id);
  const props = { required, value: value ?? '', onChange: event => change(event.target.value) };
  const name = field.title + (required ? ' *' : '');

  if (field.type === 'customer' || field.type === 'lead') {
    const currentLabel = String(record?.[field.key]) === String(value) && field.type === 'customer' ? record.customer_name : '';
    return <Lookup field={field} value={value} change={change} currentLabel={currentLabel} />;
  }
  if (field.type === 'assignee') {
    const options = assignees.data || [];
    return <label>{name}<select {...props}><option value="">Unassigned</option>
      {value && !options.some(option => String(option.id) === String(value)) && <option value={value}>{record?.assignee_name || 'Employee #' + value}</option>}
      {options.map(option => <option value={option.id} key={option.id}>{option.name}</option>)}</select>
      {(assignees.loading || assignees.error) && <small className="muted">{assignees.loading ? 'Loading employees…' : assignees.error}</small>}</label>;
  }
  if (field.type === 'select' || field.type === 'boolean') {
    return <label>{name}<select {...props}>{field.options.map(item =>
      <option value={item} key={item}>{field.type === 'boolean' ? filterLabel('active', item) : label(item)}</option>)}</select></label>;
  }
  if (field.type === 'textarea') return <label>{name}<textarea {...props} maxLength={4000} rows={4} /></label>;
  return <label>{name}<input {...props} type={field.type} minLength={field.type === 'password' ? 12 : undefined}
    maxLength={{ email: 254, tel: 40, password: 128, text: 180 }[field.type]}
    placeholder={field.type === 'password' && record?.id ? 'Leave blank to keep current password' : undefined}
    autoComplete={field.type === 'password' ? 'new-password' : undefined} /></label>;
}

function RecordForm({ kind, record, close, onSaved }) {
  const config = collections[kind];
  const [values, setValues] = useState({ ...config.defaults, ...record });
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const toast = useToast();
  const title = (record?.id ? 'Edit ' : 'New ') + config.singular;

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError('');
    const payload = Object.fromEntries(config.fields.map(({ key, type }) => {
      const value = values[key];
      if (numericTypes.includes(type)) return [key, value ? Number(value) : null];
      if (type === 'boolean') return [key, String(value) === 'true'];
      return [key, value === '' || value == null ? null : value];
    }));
    try {
      const response = record?.id ? await api.put('/' + kind + '/' + record.id, payload) : await api.post('/' + kind, payload);
      toast(label(config.singular) + (record?.id ? ' updated.' : ' created.'));
      onSaved(response.data);
      close();
    } catch (failure) {
      setError(errorText(failure));
    } finally { setBusy(false); }
  }

  return <Modal title={title} close={() => { if (!busy) close(); }}>
    <form className="record-form" onSubmit={submit}>
      <div className="form-fields">{config.fields.map(field =>
        <RecordField key={field.key} field={field} value={values[field.key]} team={config.team} record={record}
          change={value => setValues(current => ({ ...current, [field.key]: value }))} />)}</div>
      {error && <div className="alert" role="alert"><CircleAlert size={17} />{error}</div>}
      <footer className="form-actions"><button className="button" type="button" disabled={busy} onClick={close}>Cancel</button>
        <button className="button primary" disabled={busy}>{busy ? 'Saving…' : record?.id ? 'Save changes' : 'Create ' + config.singular}</button></footer>
    </form>
  </Modal>;
}

function RecordCell({ kind, column, value, row, edit }) {
  if (badgeKeys.includes(column)) return <Badge value={value} />;
  if (column === 'role') return label(value);
  if (column === 'due_date') return dateText(value);
  if (column === 'name' || column === 'title') {
    const content = <>{column === 'name' && <span className="avatar small">{initials(value)}</span>}<strong>{value}</strong></>;
    return ['customers', 'tickets'].includes(kind) ?
      <Link className="table-title" to={'/' + kind + '/' + row.id}>{content}</Link> :
      <button className="table-title" onClick={() => edit(row)}>{content}</button>;
  }
  if (column === 'customer_name' && value) return <Link className="text-link" to={'/customers/' + row.customer_id}>{value}</Link>;
  return value ?? (column === 'assignee_name' ? 'Unassigned' : '—');
}

export function Collection({ kind, user }) {
  const config = collections[kind];
  const [filters, setFilters] = useState({ order: 'newest', page: 1 });
  const [query, setQuery] = useState('');
  const [editor, setEditor] = useState(null);
  const results = useApi('/' + kind, filters);
  const rows = results.data?.items || [];

  useEffect(() => {
    const timer = setTimeout(() => setFilters(previous => ({ ...previous, q: query, page: 1 })), 220);
    return () => clearTimeout(timer);
  }, [query]);

  function filter(key, value) {
    setFilters(previous => ({ ...previous, [key]: value || undefined, page: key === 'page' ? value : 1 }));
  }

  return <>
    <Heading title={config.title} subtitle={config.subtitle}>
      <button className="button primary" onClick={() => setEditor({ assignee_id: config.team === user.role ? user.id : null })}><Plus size={17} />New {config.singular}</button>
    </Heading>
    <section className="panel table-panel" aria-label={config.title}>
      <div className="toolbar"><label className="searchbox"><Search size={18} /><input type="search" placeholder={'Search ' + config.title.toLowerCase() + '…'} aria-label={'Search ' + config.title} value={query} onChange={e => setQuery(e.target.value)} /></label>
        {config.filters.map(([key, name, options]) => <select key={key} aria-label={name} value={filters[key] ?? ''} onChange={e => filter(key, e.target.value)}>
          <option value="">{key === 'mine' ? 'All ownership' : 'All ' + name.toLowerCase()}</option>
          {options.map(value => <option key={value} value={value}>{filterLabel(key, value)}</option>)}
        </select>)}
        <select aria-label="Sort by date" className="sort" value={filters.order} onChange={e => filter('order', e.target.value)}>
          <option value="newest">Newest first</option><option value="oldest">Oldest first</option></select>
      </div>
      {results.loading || results.error || !rows.length ? <Feedback {...results} retry={results.refresh} empty={'No ' + config.title.toLowerCase() + ' match your view.'} /> :
        <div className="table-scroll"><table><thead><tr>{config.columns.map(([key, title]) => <th key={key}>{title}</th>)}<th aria-label="Actions" /></tr></thead>
          <tbody>{rows.map(row => <tr key={row.id}>{config.columns.map(([key]) => <td key={key}><RecordCell kind={kind} column={key} value={row[key]} row={row} edit={setEditor} /></td>)}
            <td><button className="icon-button" aria-label={'Edit ' + (row.title || row.name)} onClick={() => setEditor(row)}><Edit3 size={16} /></button></td></tr>)}</tbody></table></div>}
      {results.data && !results.loading && !results.error && <Pager {...results.data} onChange={value => filter('page', value)} />}
    </section>
    {editor && <RecordForm kind={kind} record={editor} close={() => setEditor(null)} onSaved={results.refresh} />}
  </>;
}

function HistoryNotes({ title, empty, items, endpoint, refresh }) {
  const [body, setBody] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const toast = useToast();
  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError('');
    try {
      await api.post(endpoint, { body });
      setBody('');
      refresh();
      toast('Note added.');
    } catch (failure) { setError(errorText(failure)); }
    finally { setBusy(false); }
  }
  return <section className="panel detail-panel">
    <h2>{title}</h2>
    <form className="note-form" onSubmit={submit}><label>Internal note<textarea required maxLength={4000} rows={3} value={body} onChange={e => setBody(e.target.value)} /></label>
      {error && <div className="alert" role="alert">{error}</div>}<button type="submit" className="button primary" disabled={busy || !body.trim()}>{busy ? 'Saving…' : 'Add note'}</button></form>
    {items.length ? <ul className="event-list">{items.map(item => <li key={item.id}><strong>{item.actor_name}</strong><time>{dateText(item.created_at)}</time><p>{item.body}</p></li>)}</ul> : <Feedback empty={empty} />}
  </section>;
}

export function CustomerDetail() {
  const { id } = useParams();
  const result = useApi('/customers/' + id);
  const [edit, setEdit] = useState(false);
  const customer = result.data;
  if (!customer || result.error) return <Feedback {...result} retry={result.refresh} />;
  return <>
    <Link className="back-link" to="/customers"><ArrowLeft size={16} />Customers</Link>
    <Heading title={customer.name} subtitle={customer.company}><button className="button" onClick={() => setEdit(true)}><Edit3 size={16} />Edit customer</button></Heading>
    <div className="detail-grid">
      <section className="panel detail-panel"><h2>Customer information</h2><dl className="detail-fields">
        <dt>Status</dt><dd><Badge value={customer.status} /></dd><dt>Email</dt><dd><a className="text-link" href={'mailto:' + customer.email}>{customer.email}</a></dd>
        <dt>Phone</dt><dd>{customer.phone || '—'}</dd><dt>Customer since</dt><dd>{dateText(customer.created_at)}</dd></dl></section>
      <HistoryNotes title="Interaction history" empty="No notes have been added." items={customer.interactions} endpoint={'/customers/' + id + '/notes'} refresh={result.refresh} />
      {'leads' in customer && <section className="panel detail-panel"><h2>Sales history</h2>
        {customer.leads.length ? <ul className="compact-list">{customer.leads.map(lead => <li key={lead.id}><strong>{lead.title}</strong><Badge value={lead.stage} /></li>)}</ul> : <Feedback empty="No accessible leads for this customer." />}</section>}
      {'tickets' in customer && <section className="panel detail-panel"><h2>Support history</h2>
        {customer.tickets.length ? <ul className="compact-list">{customer.tickets.map(ticket => <li key={ticket.id}><Link className="text-link" to={'/tickets/' + ticket.id}>{ticket.title}</Link><Badge value={ticket.status} /></li>)}</ul> : <Feedback empty="No accessible tickets for this customer." />}</section>}
    </div>
    {edit && <RecordForm kind="customers" record={customer} close={() => setEdit(false)} onSaved={result.refresh} />}
  </>;
}

export function TicketDetail({ user }) {
  const { id } = useParams();
  const navigate = useNavigate();
  const result = useApi('/tickets/' + id);
  const [edit, setEdit] = useState(false);
  const ticket = result.data;
  if (!ticket || result.error) return <Feedback {...result} retry={result.refresh} />;

  return <>
    <Link className="back-link" to="/tickets"><ArrowLeft size={16} />Tickets</Link>
    <Heading title={ticket.title} subtitle={'Ticket #' + ticket.id}><button className="button" onClick={() => setEdit(true)}><Edit3 size={16} />Edit ticket</button></Heading>
    <div className="detail-grid">
      <section className="panel detail-panel"><h2>Ticket details</h2><dl className="detail-fields">
        <dt>Status</dt><dd><Badge value={ticket.status} /></dd><dt>Priority</dt><dd><Badge value={ticket.priority} /></dd>
        <dt>Customer</dt><dd><Link className="text-link" to={'/customers/' + ticket.customer_id}>{ticket.customer_name || 'View customer'}</Link></dd>
        <dt>Assignee</dt><dd>{ticket.assignee_name || 'Unassigned'}</dd>
        <dt>Created</dt><dd>{dateText(ticket.created_at)}</dd></dl><p className="pre-wrap">{ticket.description}</p></section>
      <HistoryNotes title="Internal comments" empty="No internal comments yet." items={ticket.comments} endpoint={'/tickets/' + id + '/comments'} refresh={result.refresh} />
      <section className="panel detail-panel"><h2>Ticket activity</h2>
        {ticket.history.length ? <ul className="event-list">{ticket.history.map(item => <li key={item.id}><strong>{label(item.action)}</strong><time>{dateText(item.created_at)}</time>
          <p>{item.actor_name}{(item.before || item.after) && ' · ' + (label(item.before) || '—') + ' → ' + (label(item.after) || '—')}</p></li>)}</ul> : <Feedback empty="No ticket activity yet." />}</section>
    </div>
    {edit && <RecordForm kind="tickets" record={ticket} close={() => setEdit(false)} onSaved={updated => {
      if (user.role === "support" && updated.assignee_id && updated.assignee_id !== user.id) navigate("/tickets");
      else result.refresh();
    }} />}
  </>;
}

function PipelineLane({ stage, revision, move, moving }) {
  const [page, setPage] = useState(1);
  const results = useApi('/leads', { stage, page, size: 8 });
  useEffect(() => {
    if (revision) results.refresh();
  }, [revision]);
  const items = results.data?.items || [];
  useEffect(() => {
    if (page > 1 && results.data && !results.loading && items.length === 0) setPage(page - 1);
  }, [page, results.loading, results.data, items.length]);
  return <section className="pipeline-lane"><header><h2>{label(stage)}</h2><span>{results.data?.total ?? '—'}</span></header>
    {results.loading || results.error || !items.length ? <Feedback {...results} retry={results.refresh} empty="No leads" /> :
      items.map(lead => <article key={lead.id} className="pipeline-card">
        <strong>{lead.title}</strong><p>{lead.customer_name || 'Customer #' + lead.customer_id}</p><Badge value={lead.temperature} />
        <label>Move to<select value={stage} disabled={moving === lead.id} aria-label={'Move ' + lead.title} onChange={e => move(lead.id, e.target.value)}>
          {stages.map(value => <option value={value} key={value}>{label(value)}</option>)}</select></label>
      </article>)}
    {results.data?.total > 8 && <Pager {...results.data} onChange={setPage} />}
  </section>;
}

export function Pipeline() {
  const [revision, setRevision] = useState(0);
  const [moving, setMoving] = useState(null);
  const [error, setError] = useState('');
  const toast = useToast();
  async function move(id, stage) {
    setMoving(id);
    setError('');
    try {
      await api.patch('/leads/' + id + '/stage', { stage });
      setRevision(value => value + 1);
      toast('Lead moved to ' + label(stage) + '.');
    } catch (failure) { setError(errorText(failure)); }
    finally { setMoving(null); }
  }
  return <>
    <Heading title="Sales pipeline" subtitle="See where each lead stands and move it to its next stage."><Link to="/leads" className="button">View leads <ChevronRight size={16} /></Link></Heading>
    {error && <div className="alert" role="alert">{error}</div>}
    <div className="pipeline-board">{stages.map(stage => <PipelineLane key={stage} stage={stage} revision={revision} move={move} moving={moving} />)}</div>
  </>;
}
