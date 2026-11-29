import {
  Activity, Building2, CalendarClock, CircleHelp, ClipboardList, Columns3, ContactRound,
  LayoutDashboard, Headphones, HeartPulse, SearchCheck, Settings, Sparkles, Target, UsersRound,
} from 'lucide-react';

export const stages = ['new', 'contacted', 'qualified', 'proposal', 'negotiation', 'converted', 'lost'];
export const ticketStatuses = ['open', 'in_progress', 'waiting_for_customer', 'escalated', 'resolved', 'closed'];
export const roles = { admin: 'Admin', sales: 'Sales & Marketing', support: 'Support' };
export const labels = { ...roles, in_progress: 'In progress', waiting_for_customer: 'Waiting for customer',
  details_updated: 'Details updated', signed_in: 'Signed in', assignee_changed: 'Assignment changed' };
export const label = value => labels[value] || (typeof value === 'string' ? value.replaceAll('_', ' ').replace(/^./, c => c.toUpperCase()) : value);
export const initials = value => value.trim().split(/\s+/).slice(0, 2).map(part => part[0]).join('').toUpperCase();
export const dateText = value => value ? new Intl.DateTimeFormat(undefined, { day: 'numeric', month: 'short', year: 'numeric' })
  .format(new Date(value.length === 10 ? value + 'T00:00:00' : value)) : '—';

export const nav = [
  { name: 'Overview', path: '/', icon: LayoutDashboard, section: 'Workspace' },
  { name: 'Customers', path: '/customers', icon: Building2, section: 'Workspace' },
  { name: 'Employees', path: '/employees', icon: ContactRound, section: 'Administration', roles: ['admin'] },
  { name: 'Teams', path: '/teams', icon: UsersRound, section: 'Administration', roles: ['admin'] },
  { name: 'Activity log', path: '/activity', icon: Activity, section: 'Administration', roles: ['admin'] },
  { name: 'Settings', path: '/settings', icon: Settings, section: 'Administration', roles: ['admin'] },
  { name: 'Leads', path: '/leads', icon: Target, section: 'Sales & Marketing', roles: ['sales'] },
  { name: 'Pipeline', path: '/pipeline', icon: Columns3, section: 'Sales & Marketing', roles: ['sales'] },
  { name: 'Follow-ups', path: '/tasks', icon: CalendarClock, section: 'Sales & Marketing', roles: ['sales'] },
  { name: 'Tickets', path: '/tickets', icon: ClipboardList, section: 'Support', roles: ['support'] },
];

export const aiModules = [
  { name: 'AI Customer Support', key: 'customer-support', icon: Headphones, roles: ['support'] },
  { name: 'Investigation Agent', key: 'investigation', icon: SearchCheck, roles: ['support'] },
  { name: 'Lead Intelligence', key: 'lead-qualification', icon: Sparkles, roles: ['sales'] },
  { name: 'Sentiment & Churn', key: 'sentiment-churn', icon: HeartPulse, roles: ['sales'] },
].map(item => ({ ...item, path: '/ai/' + item.key, section: 'Planned AI' }));

const field = (key, title, type = 'text', options, required = false) => ({ key, title, type, options, required });
const text = (key, title) => field(key, title, 'text', null, true);
const choose = (key, title, options) => field(key, title, 'select', options, true);
const assignee = field('assignee_id', 'Assignee', 'assignee');
const customer = field('customer_id', 'Customer', 'customer', null, true);
const description = field('description', 'Description', 'textarea');

export const collections = {
  customers: {
    title: 'Customers', singular: 'customer', subtitle: 'Manage your shared customer directory and interaction history.',
    defaults: { status: 'prospect' }, filters: [['status', 'Status', ['active', 'prospect', 'inactive']]],
    columns: [['name', 'Customer'], ['company', 'Company'], ['email', 'Email'], ['status', 'Status']],
    fields: [text('name', 'Full name'), field('company', 'Company'), field('email', 'Email', 'email', null, true),
      field('phone', 'Phone', 'tel'), choose('status', 'Status', ['active', 'prospect', 'inactive'])],
  },
  employees: {
    title: 'Employees', singular: 'employee', subtitle: 'Manage employee accounts, access, and team roles.',
    defaults: { role: 'sales', active: true }, filters: [['role', 'Role', Object.keys(roles)], ['active', 'Account', ['true', 'false']]],
    columns: [['name', 'Employee'], ['email', 'Email'], ['role', 'Role'], ['active', 'Account']],
    fields: [text('name', 'Full name'), field('email', 'Email', 'email', null, true), choose('role', 'Role', Object.keys(roles)),
      field('active', 'Account', 'boolean', ['true', 'false']), field('password', 'Password', 'password')],
  },
  leads: {
    title: 'Leads', singular: 'lead', team: 'sales', subtitle: 'Track prospects, ownership, and the next step in your pipeline.',
    defaults: { stage: 'new', temperature: 'warm' },
    filters: [['stage', 'Stage', stages], ['temperature', 'Temperature', ['hot', 'warm', 'cold']], ['mine', 'Ownership', ['true']]],
    columns: [['title', 'Lead'], ['customer_name', 'Customer'], ['stage', 'Stage'], ['temperature', 'Temperature'], ['assignee_name', 'Assignee']],
    fields: [text('title', 'Lead title'), customer, assignee, choose('stage', 'Pipeline stage', stages),
      choose('temperature', 'Temperature', ['hot', 'warm', 'cold']), description],
  },
  tasks: {
    title: 'Follow-ups', singular: 'follow-up', team: 'sales', subtitle: 'Schedule the next action and track follow-ups to completion.',
    defaults: { status: 'pending' }, filters: [['status', 'Status', ['pending', 'in_progress', 'completed']]],
    columns: [['title', 'Follow-up'], ['due_date', 'Due date'], ['status', 'Status'], ['assignee_name', 'Assignee']],
    fields: [text('title', 'Follow-up title'), field('lead_id', 'Related lead', 'lead'), assignee,
      field('due_date', 'Due date', 'date', null, true), choose('status', 'Status', ['pending', 'in_progress', 'completed']), description],
  },
  tickets: {
    title: 'Tickets', singular: 'ticket', team: 'support', subtitle: 'Triage customer issues and keep track of each resolution.',
    defaults: { status: 'open', priority: 'normal' },
    filters: [['status', 'Status', ticketStatuses], ['priority', 'Priority', ['low', 'normal', 'high', 'urgent']], ['mine', 'Ownership', ['true']]],
    columns: [['title', 'Ticket'], ['customer_name', 'Customer'], ['status', 'Status'], ['priority', 'Priority'], ['assignee_name', 'Assignee']],
    fields: [text('title', 'Ticket subject'), customer, assignee, choose('status', 'Status', ticketStatuses),
      choose('priority', 'Priority', ['low', 'normal', 'high', 'urgent']), { ...description, required: true }],
  },
};

export const dashboardIcons = { leads: Target, customers: Building2, employees: UsersRound, tickets: CircleHelp };
