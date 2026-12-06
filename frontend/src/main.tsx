import { useEffect, useState } from 'react';
import type { FormEvent } from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';

type Priority = 'low' | 'medium' | 'high';
type Task = {
  id: number;
  title: string;
  description: string;
  priority: Priority;
  completed: boolean;
};

function App() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loadState, setLoadState] = useState<'loading' | 'ready' | 'failed'>('loading');
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  async function loadTasks() {
    setLoadState('loading');
    try {
      const response = await fetch('/api/tasks');
      if (!response.ok) throw new Error();
      const items: Task[] = await response.json();
      setTasks(items);
      setLoadState('ready');
    } catch {
      setLoadState('failed');
    }
  }

  useEffect(() => { void loadTasks(); }, []);

  async function addTask(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const fields = new FormData(form);
    const title = String(fields.get('title')).trim();
    setMessage('');
    setError('');
    if (!title) {
      setError('Enter a task title.');
      form.querySelector('input')?.focus();
      return;
    }
    setSaving(true);
    try {
      const response = await fetch('/api/tasks', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...Object.fromEntries(fields), title }),
      });
      if (!response.ok) throw new Error();
      const created: Task = await response.json();
      setTasks(current => [created, ...current]);
      setMessage('Task added.');
      form.reset();
    } catch {
      setError('Could not confirm the save. Your input is still here. Reload the task list before retrying.');
    } finally {
      setSaving(false);
    }
  }

  return (
    <>
      <header className="top"><div className="top-inner">
        <span className="mark" aria-hidden="true">✓</span><span className="brand">Daymark</span>
        <span className="workspace">Personal workspace</span>
      </div></header>
      <main>
        <div className="hero"><h1>Your tasks</h1><p>Capture what you need to do and set its priority.</p></div>
        <div className="board">
          <section aria-labelledby="list-title" className="panel list">
            <div className="panel-head"><h2 id="list-title">Task list</h2>
              {loadState === 'ready' && <span className="count">{tasks.length}</span>}
            </div>
            {loadState === 'loading' && <p role="status">Loading tasks…</p>}
            {loadState === 'failed' && <div role="alert">
              <p>Couldn’t load your tasks. Check that the backend is running.</p>
              <button type="button" className="secondary" onClick={loadTasks}>Try again</button>
            </div>}
            {loadState === 'ready' && (tasks.length === 0
              ? <div className="empty"><span aria-hidden="true">✓</span><h3>No tasks yet</h3><p>Add a task to get started.</p></div>
              : <ul>{tasks.map(task => <li key={task.id}>
                <span className="task-marker" aria-hidden="true"></span>
                <div className="task-copy"><h3>{task.title}</h3>{task.description && <p>{task.description}</p>}</div>
                <span className={'priority ' + task.priority}>{task.priority}</span>
              </li>)}</ul>)}
          </section>
          <section aria-labelledby="form-title" className="panel editor">
            <h2 id="form-title">New task</h2>
            <form onSubmit={addTask}>
              <fieldset disabled={saving}>
                <label htmlFor="title">Title</label>
                <input id="title" name="title" required maxLength={160} placeholder="e.g. Draft the project brief" />
                <label htmlFor="description">Description <span>optional</span></label>
                <textarea id="description" name="description" maxLength={4000} rows={4} placeholder="Add context or next steps" />
                <label htmlFor="priority">Priority</label>
                <select id="priority" name="priority" defaultValue="medium">
                  <option value="low">Low</option><option value="medium">Medium</option><option value="high">High</option>
                </select>
              </fieldset>
              <button disabled={saving || loadState !== 'ready'}>{saving ? 'Adding…' : '+ Add task'}</button>
              {error && <><p className="error" role="alert">{error}</p><button className="secondary" type="button" onClick={loadTasks}>Reload task list</button></>}
              <p className="status" role="status">{message}</p>
            </form>
          </section>
        </div>
      </main>
    </>
  );
}

createRoot(document.getElementById('root')!).render(<App />);
