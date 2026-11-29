import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Activity, ArrowUpRight, CalendarClock, CheckCircle2, Clock3, Headphones, Layers3, Target, UserRoundCheck } from 'lucide-react';

import { dashboardIcons, dateText, label, roles } from './config';
import { Badge, Feedback, Heading, useApi } from './ui';

const colors = ['#33836f', '#79ab98', '#a0cbbb', '#537b70', '#e4bd72', '#286759', '#cbd8d4'];

function Metric({ title, amount, hint, icon: Icon, variant }) {
  return <article className={'panel metric ' + variant}><div className="metric-head"><div className="metric-icon"><Icon size={20} /></div><span>{title}</span></div>
    <strong>{amount ?? '—'}</strong><p>{hint}</p></article>;
}

function BarChart({ title, caption, values, link, linkText }) {
  const entries = Object.entries(values);
  const max = Math.max(1, ...Object.values(values));
  return <section className="panel chart-panel"><div className="panel-title"><div><h2>{title}</h2><p>{caption}</p></div><Link className="text-link panel-link" to={link}>{linkText}<ArrowUpRight size={15} /></Link></div>
    <div className="bar-chart" aria-label={title}>
      {entries.map(([key, value], index) => <div className="bar-row" key={key}><span>{label(key)}</span><div className="bar-track"><div style={{ width: (value / max * 100) + '%', backgroundColor: colors[index % colors.length] }} /></div><strong>{value}</strong></div>)}
    </div>
  </section>;
}

function StatusChart({ values }) {
  const entries = Object.entries(values);
  const total = Object.values(values).reduce((sum, value) => sum + value, 0);
  let cursor = 0;
  const gradient = entries.map(([, value], index) => {
    const from = cursor;
    cursor += value / total * 100;
    return colors[index] + ' ' + from + '% ' + cursor + '%';
  }).join(', ');
  return <section className="panel chart-panel"><div className="panel-title"><div><h2>Ticket status</h2><p>Current distribution of support tickets</p></div><Link className="text-link panel-link" to="/tickets">View tickets<ArrowUpRight size={15} /></Link></div>
    <div className="status-chart"><div className="donut" style={{ background: total ? 'conic-gradient(' + gradient + ')' : '#edf2f0' }}><div><strong>{total}</strong><span>Total tickets</span></div></div>
      <ul className="legend">{entries.map(([key, value], index) => <li key={key}><i style={{ background: colors[index] }} /><span>{label(key)}</span><strong>{value}</strong></li>)}</ul></div>
  </section>;
}

function ActivityFeed({ entries }) {
  return <section className="panel dashboard-feed"><div className="panel-title"><div><h2>Recent activity</h2><p>Latest changes across the CRM</p></div><Link className="text-link panel-link" to="/activity">View activity<ArrowUpRight size={15} /></Link></div>
    {entries.length ? <ul className="feed-list">{entries.map(entry => <li key={entry.id}><span className="feed-icon"><Activity size={16} /></span>
      <div><strong>{entry.actor_name}</strong><p>{label(entry.action)} · {label(entry.resource)}{entry.resource_id ? ' #' + entry.resource_id : ''}</p></div>
      <time>{dateText(entry.created_at)}</time></li>)}</ul> : <Feedback empty="No activity has been recorded yet." />}
  </section>;
}

function AdminDashboard({ data }) {
  const statuses = data.ticket_statuses;
  const metrics = [
    ['employees', 'Total employees', data.active_employees + ' active accounts', 'mint'],
    ['customers', 'Total customers', 'Shared customer directory', 'blue'],
    ['leads', 'Total leads', data.pipeline.converted + ' converted', 'gold'],
    ['tickets', 'Total tickets', statuses.open + ' open · ' + statuses.resolved + ' resolved', 'lilac'],
  ];
  return <>
    <div className="metric-grid">{metrics.map(([key, title, hint, variant]) => <Metric key={key} title={title} amount={data[key]} hint={hint} icon={dashboardIcons[key]} variant={variant} />)}</div>
    <div className="dashboard-grid"><BarChart title="Sales pipeline" caption="Lead volume by stage" values={data.pipeline} link="/pipeline" linkText="View pipeline" /><StatusChart values={statuses} /></div>
    <ActivityFeed entries={data.recent_activity} />
  </>;
}

function SalesDashboard({ data }) {
  return <>
    <div className="metric-grid">
      <Metric title="Visible leads" amount={data.leads} icon={Target} variant="mint" hint={Object.entries(data.temperatures).map(([key, count]) => count + ' ' + key).join(' · ')} />
      <Metric title="Assigned to me" amount={data.assigned} icon={UserRoundCheck} variant="blue" hint="Leads you own" />
      <Metric title="Open follow-ups" amount={data.task_statuses.pending + data.task_statuses.in_progress} icon={CalendarClock} variant="gold" hint={data.task_statuses.completed + ' completed'} />
      <Metric title="Conversion rate" amount={data.conversion_rate + '%'} icon={CheckCircle2} variant="lilac" hint={data.pipeline.converted + ' converted leads'} />
    </div>
    <div className="dashboard-grid">
      <BarChart title="Sales pipeline" caption="Lead volume by stage" values={data.pipeline} link="/pipeline" linkText="View pipeline" />
      <section className="panel chart-panel"><div className="panel-title"><div><h2>Upcoming follow-ups</h2><p>Ordered by due date</p></div><Link className="text-link panel-link" to="/tasks">View follow-ups<ArrowUpRight size={15} /></Link></div>
        {data.upcoming.length ? <ul className="compact-list">{data.upcoming.map(item => <li key={item.id}><strong>{item.title}</strong><span>{dateText(item.due_date)}</span></li>)}</ul> : <Feedback empty="No pending follow-ups." />}
      </section>
    </div>
  </>;
}

function SupportDashboard({ data }) {
  const statuses = data.ticket_statuses;
  return <>
    <div className="metric-grid">
      <Metric title="Visible tickets" amount={data.tickets} icon={Headphones} variant="mint" hint={data.assigned + ' assigned to you'} />
      <Metric title="Open tickets" amount={statuses.open} icon={Layers3} variant="blue" hint="Ready for triage" />
      <Metric title="In progress" amount={statuses.in_progress} icon={Clock3} variant="gold" hint={statuses.waiting_for_customer + ' waiting for customer'} />
      <Metric title="Resolved" amount={statuses.resolved} icon={CheckCircle2} variant="lilac" hint={statuses.closed + ' closed'} />
    </div>
    <div className="dashboard-grid">
      <StatusChart values={statuses} />
      <section className="panel chart-panel"><div className="panel-title"><div><h2>Team workload</h2><p>Active tickets by assignee</p></div></div>
        {data.workload.length ? <ul className="compact-list">{data.workload.map(employee => <li key={employee.id}><strong>{employee.name}</strong><span>{employee.tickets.open} active · {employee.tickets.total} total</span></li>)}</ul> : <Feedback empty="No active support employees." />}
      </section>
    </div>
    <section className="panel dashboard-feed"><div className="panel-title"><div><h2>Recent tickets</h2><p>Latest tickets in your queue</p></div></div>
      {data.recent_tickets.length ? <ul className="compact-list">{data.recent_tickets.map(ticket => <li key={ticket.id}><Link className="text-link" to={'/tickets/' + ticket.id}>{ticket.title}</Link><Badge value={ticket.status} /></li>)}</ul> : <Feedback empty="No tickets in your queue." />}
    </section>
  </>;
}

export function Dashboard({ user }) {
  const [workspace, setWorkspace] = useState(user.role);
  const result = useApi('/dashboard/' + workspace);
  const descriptions = {
    admin: 'Monitor sales, support, and team activity across your CRM.',
    sales: 'Track your lead pipeline, assignments, and upcoming follow-ups.',
    support: 'Review your ticket queue, resolutions, and team workload.',
  };
  const DashboardView = { admin: AdminDashboard, sales: SalesDashboard, support: SupportDashboard }[workspace];
  return <>
    <Heading title={workspace === 'admin' ? 'CRM overview' : roles[workspace] + ' overview'} subtitle={descriptions[workspace]}>
      {user.role === 'admin' && <select className="workspace-select" aria-label="Dashboard workspace" value={workspace} onChange={e => setWorkspace(e.target.value)}>
        {Object.entries(roles).map(([key, title]) => <option key={key} value={key}>{title} dashboard</option>)}</select>}
    </Heading>
    {result.loading || result.error || !result.data ? <Feedback {...result} retry={result.refresh} /> : <DashboardView data={result.data} />}
  </>;
}
