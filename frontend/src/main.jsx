import { StrictMode, createContext, useContext, useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter, Link, NavLink, Route, Routes, useLocation, useNavigate } from 'react-router-dom';
import { CircleAlert, Compass, LogOut, Menu, PanelTop, X } from 'lucide-react';

import { api, errorText, readToken, saveToken } from './api';
import { aiModules, collections, initials, nav, roles } from './config';
import { Dashboard } from './dashboard';
import { Collection, CustomerDetail, Pipeline, TicketDetail } from './records';
import { ActivityPage, AIPage, SettingsPage, TeamsPage } from './system';
import { Feedback, ToastProvider } from './ui';
import './styles.css';

const Auth = createContext(null);

function Brand() {
  return <div className="brand"><span className="brand-mark"><Compass size={23} /></span><span>AI Powered CRM</span></div>;
}

function Login({ onLogin }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError('');
    try {
      const { data } = await api.post('/auth/token', new URLSearchParams({ username: email, password }));
      saveToken(data.access_token);
      const profile = await api.get('/auth/me');
      onLogin(profile.data);
    } catch (failure) {
      saveToken(null);
      setError(errorText(failure));
    } finally {
      setBusy(false);
    }
  }

  return <main className="login-layout">
    <aside className="login-brand"><Brand /><div className="login-art" aria-hidden="true"><Compass /></div>
      <div className="login-message"><p>Sales and support in one shared workspace.</p></div></aside>
    <section className="login-content"><form className="login-form" onSubmit={submit}>
      <h1>Sign in to AI Powered CRM</h1><p className="muted">Use your employee account to open your workspace.</p>
      <label>Email address<input type="email" autoComplete="username" required value={email} onChange={e => setEmail(e.target.value)} /></label>
      <label>Password<input type="password" autoComplete="current-password" required value={password} onChange={e => setPassword(e.target.value)} /></label>
      {error && <div role="alert" className="alert"><CircleAlert size={16} />{error}</div>}
      <button className="button primary" disabled={busy}>{busy ? 'Signing in…' : 'Sign in'}</button>
    </form></section>
  </main>;
}

function Missing() {
  return <div className="panel missing"><h1>Page unavailable</h1><p className="muted">This page may belong to another workspace.</p><Link to="/" className="button primary">Back to overview</Link></div>;
}

function Workspace() {
  const { user, logout } = useContext(Auth);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [organization, setOrganization] = useState('AI Powered CRM');
  const location = useLocation();
  const accessible = entry => !entry.roles || user.role === 'admin' || entry.roles.includes(user.role);
  const menu = [...nav, ...aiModules].filter(accessible);
  const sections = [...new Set(menu.map(item => item.section))];
  const current = menu.find(item => item.path === location.pathname || (item.path !== '/' && location.pathname.startsWith(item.path + '/')));

  useEffect(() => {
    const update = () => api.get('/organization').then(({ data }) => setOrganization(data.name)).catch(() => {});
    update();
    window.addEventListener('crm:settings', update);
    return () => window.removeEventListener('crm:settings', update);
  }, []);

  return <div className="app-shell">
    {mobileOpen && <button aria-label="Close navigation" className="mobile-backdrop" onClick={() => setMobileOpen(false)} />}
    <aside className={'sidebar' + (mobileOpen ? ' sidebar-open' : '')}>
      <div className="sidebar-brand"><Link to="/" onClick={() => setMobileOpen(false)}><Brand /></Link>
        <button className="icon-button mobile-control" aria-label="Close menu" onClick={() => setMobileOpen(false)}><X size={20} /></button></div>
      <nav aria-label="Workspace navigation">
        {sections.map(section => <div key={section} className="nav-section"><p>{section}</p>
          {menu.filter(item => item.section === section).map(({ name, path, icon: Icon }) => (
            <NavLink key={path} to={path} end={path === '/'} className="nav-link" onClick={() => setMobileOpen(false)}><Icon size={17} />{name}</NavLink>
          ))}
        </div>)}
      </nav>
      <div className="sidebar-user"><div className="avatar">{initials(user.name)}</div><div className="user-text"><strong>{user.name}</strong><span>{roles[user.role]}</span></div>
        <button className="icon-button" type="button" title="Sign out" aria-label="Sign out" onClick={logout}><LogOut size={17} /></button></div>
    </aside>
    <div className="workspace">
      <header className="topbar"><button className="icon-button mobile-control" aria-label="Open menu" onClick={() => setMobileOpen(true)}><Menu /></button>
        <div className="breadcrumb"><PanelTop size={17} /><span>{organization}</span><span className="crumb-divider">/</span><strong>{current?.name || 'Workspace'}</strong></div>
        <span className="top-role">{roles[user.role]}</span></header>
      <main className="content" id="workspace-main">
        <Routes>
          <Route index element={<Dashboard user={user} />} />
          {user.role === 'admin' && <>
            <Route path="/teams" element={<TeamsPage />} /><Route path="/activity" element={<ActivityPage />} /><Route path="/settings" element={<SettingsPage />} />
          </>}
          {Object.keys(collections).filter(key => menu.some(item => item.path === '/' + key)).map(key =>
            <Route key={key} path={key} element={<Collection key={key} kind={key} user={user} />} />)}
          <Route path="customers/:id" element={<CustomerDetail user={user} />} />
          {accessible({ roles: ['support'] }) && <Route path="tickets/:id" element={<TicketDetail user={user} />} />}
          {accessible({ roles: ['sales'] }) && <Route path="/pipeline" element={<Pipeline />} />}
          {aiModules.filter(accessible).map(item => <Route key={item.key} path={item.path} element={<AIPage key={item.key} module={item} />} />)}
          <Route path="*" element={<Missing />} />
        </Routes>
      </main>
    </div>
  </div>;
}

function App() {
  const navigate = useNavigate();
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(Boolean(readToken()));
  const [profileError, setProfileError] = useState('');
  const [retry, setRetry] = useState(0);

  useEffect(() => {
    let active = true;
    function logout() {
      saveToken(null);
      setUser(null);
      setProfileError('');
    }
    window.addEventListener('crm:expired', logout);
    if (readToken()) api.get('/auth/me').then(({ data }) => {
      if (active) setUser(data);
    }).catch(error => {
      if (active && error.response?.status !== 401) setProfileError(errorText(error));
    }).finally(() => { if (active) setLoading(false); });
    return () => { active = false; window.removeEventListener('crm:expired', logout); };
  }, [retry]);

  if (loading) return <main className="screen-center"><Feedback loading /></main>;
  if (profileError) return <main className="screen-center"><Feedback error={profileError} retry={() => {
    setProfileError(''); setLoading(true); setRetry(retry + 1);
  }} /></main>;
  if (!user) return <Login onLogin={setUser} />;
  return <Auth.Provider value={{ user, logout: () => { saveToken(null); setUser(null); navigate('/', { replace: true }); } }}><Workspace /></Auth.Provider>;
}

createRoot(document.getElementById('root')).render(<StrictMode><BrowserRouter><ToastProvider><App /></ToastProvider></BrowserRouter></StrictMode>);
