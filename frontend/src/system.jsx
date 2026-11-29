import { useState } from 'react';
import { Activity, Clock3, Layers3, Save, UsersRound } from 'lucide-react';

import { api, errorText } from './api';
import { dateText, initials, label } from './config';
import { Badge, Feedback, Heading, Pager, useApi, useToast } from './ui';

export function TeamsPage() {
  const result = useApi('/teams');
  return <>
    <Heading title="Teams" subtitle="Monitor employee assignments and open work by team." />
    {result.loading || result.error ? <Feedback {...result} retry={result.refresh} /> : ['sales', 'support'].map(role => {
      const members = (result.data || []).filter(person => person.role === role);
      const sales = role === 'sales';
      return <section className="panel team-panel" key={role}><div className="panel-title"><div><h2><UsersRound size={20} />{label(role)}</h2><p>{members.length} {members.length === 1 ? 'employee' : 'employees'}</p></div></div>
        {members.length ? <div className="table-scroll"><table><thead><tr><th>Employee</th><th>Account</th><th>{sales ? 'Open leads' : 'Active tickets'}</th><th>{sales ? 'Total leads' : 'Total tickets'}</th>{sales && <th>Open follow-ups</th>}</tr></thead>
          <tbody>{members.map(member => <tr key={member.id}><td><span className="table-title"><span className="avatar small">{initials(member.name)}</span><strong>{member.name}</strong></span></td>
            <td><Badge value={member.active} /></td><td>{sales ? member.leads.open : member.tickets.open}</td><td>{sales ? member.leads.total : member.tickets.total}</td>{sales && <td>{member.tasks.open}</td>}</tr>)}</tbody></table></div> : <Feedback empty="No employees on this team." />}
      </section>;
    })}
  </>;
}

export function ActivityPage() {
  const [page, setPage] = useState(1);
  const [order, setOrder] = useState('newest');
  const result = useApi('/activity', { page, order });
  const rows = result.data?.items || [];
  return <>
    <Heading title="Activity log" subtitle="Review employee sign-ins and changes to CRM records." />
    <section className="panel table-panel"><div className="toolbar"><span className="toolbar-label"><Activity size={18} />System activity</span>
      <select className="sort" aria-label="Sort by time" value={order} onChange={e => { setOrder(e.target.value); setPage(1); }}><option value="newest">Newest first</option><option value="oldest">Oldest first</option></select></div>
      {result.loading || result.error || !rows.length ? <Feedback {...result} retry={result.refresh} empty="No activity has been recorded." /> :
        <div className="table-scroll"><table><thead><tr><th>Employee</th><th>Action</th><th>Record</th><th>Date</th></tr></thead>
          <tbody>{rows.map(item => <tr key={item.id}><td><strong>{item.actor_name}</strong></td><td>{label(item.action)}</td>
            <td>{label(item.resource)}{item.resource_id ? ' #' + item.resource_id : ''}</td><td>{dateText(item.created_at)} · {new Date(item.created_at).toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' })}</td></tr>)}</tbody></table></div>}
      {result.data && !result.loading && !result.error && <Pager {...result.data} onChange={setPage} />}
    </section>
  </>;
}

function SettingsForm({ record }) {
  const [name, setName] = useState(record.organization_name);
  const [email, setEmail] = useState(record.support_email || '');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const toast = useToast();
  async function submit(event) {
    event.preventDefault();
    setError('');
    setBusy(true);
    try {
      const { data } = await api.put('/settings', { organization_name: name, support_email: email || null });
      setName(data.organization_name);
      setEmail(data.support_email || '');
      window.dispatchEvent(new Event('crm:settings'));
      toast('Settings saved.');
    } catch (failure) { setError(errorText(failure)); }
    finally { setBusy(false); }
  }
  return <form className="settings-form panel detail-panel" onSubmit={submit}><h2>Organization</h2>
    <label>Organization name<input required maxLength={180} value={name} onChange={e => setName(e.target.value)} /></label>
    <label>Support email<input type="email" maxLength={254} value={email} onChange={e => setEmail(e.target.value)} /></label>
    {error && <div className="alert" role="alert">{error}</div>}
    <button className="button primary" disabled={busy}><Save size={16} />{busy ? 'Saving…' : 'Save changes'}</button>
  </form>;
}

export function SettingsPage() {
  const result = useApi('/settings');
  return <><Heading title="Settings" subtitle="Update the organization details used in the CRM." />
    {result.loading || result.error || !result.data ? <Feedback {...result} retry={result.refresh} /> : <SettingsForm record={result.data} />}</>;
}

export function AIPage({ module }) {
  const result = useApi('/ai/' + module.key + '/status');
  const Icon = module.icon;
  return result.loading || result.error || !result.data ? <Feedback {...result} retry={result.refresh} /> : <>
    <Heading title={result.data.title} subtitle={result.data.description} />
    <section className="panel planned-hero"><div className="planned-icon"><Icon size={32} /></div><div><Badge value={result.data.status} />
      <h2>Integration workspace</h2><p>This module is planned. The sections below are reserved for its future integration.</p></div></section>
    <div className="planned-grid">{result.data.reserved_sections.map(section => <section className="panel planned-card" key={section}>
      <Layers3 size={22} /><h2>{section}</h2><span><Clock3 size={14} />Available in a future release</span></section>)}</div>
  </>;
}
