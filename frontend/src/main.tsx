import { useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';

type Priority = 'low' | 'medium' | 'high';
type TaskFields = {
  title: string;
  description: string;
  priority: Priority;
  category_id: number | null;
};
type Task = TaskFields & { id: number; completed: boolean; next_steps: string[] };
type Suggestion = Pick<Task, 'title' | 'description' | 'priority' | 'next_steps'>;
type Category = { id: number; name: string };
type TaskStatus = 'all' | 'open' | 'completed';

async function request<T>(path: string, method = 'GET', body?: object): Promise<T> {
  const response = await fetch('/api/' + path, {
    method,
    headers: body && { 'Content-Type': 'application/json' },
    body: body && JSON.stringify(body),
  });
  if (!response.ok) {
    const problem = await response.json().catch(() => null);
    const detail = problem?.detail;
    throw new Error(typeof detail === 'string' ? detail
      : response.status === 422 ? 'Check the form fields and try again.' : 'The request could not be completed.');
  }
  return response.status === 204 ? undefined as T : response.json();
}

function CategoryOptions({ categories }: { categories: Category[] }) {
  return <>{categories.map(category => <option key={category.id} value={category.id}>{category.name}</option>)}</>;
}

function NextSteps({ steps }: { steps: string[] }) {
  return <ul className="next-steps" aria-label="Next steps">
    {steps.map((step, index) => <li key={index}>{step}</li>)}
  </ul>;
}

function SuggestionPanel({ task, disabled, close, apply }: {
  task: Task;
  disabled: boolean;
  close: () => void;
  apply: (suggestion: Suggestion) => Promise<boolean>;
}) {
  const [includeDescription, setIncludeDescription] = useState(false);
  const [pending, setPending] = useState(false);
  const [preview, setPreview] = useState<Suggestion>();
  const [error, setError] = useState('');
  const heading = useRef<HTMLHeadingElement>(null);

  useEffect(() => { heading.current?.focus(); }, [preview]);

  async function generate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPending(true);
    setError('');
    try {
      setPreview(await request<Suggestion>('suggestions', 'POST', {
        title: task.title,
        priority: task.priority,
        ...(includeDescription ? { description: task.description } : {}),
        confirmed: true,
      }));
    } catch (problem) {
      setError((problem as Error).message);
    } finally {
      setPending(false);
    }
  }

  return <section className="suggestion" aria-labelledby="suggestion-title">
    <h3 id="suggestion-title" ref={heading} tabIndex={-1}>{preview ? 'Suggestion preview' : 'Get an AI suggestion'}</h3>
    {preview
      ? <>
          <dl>
            <dt>Title</dt><dd>{preview.title}</dd>
            <dt>Description</dt><dd>{preview.description}</dd>
            <dt>Priority</dt><dd className="suggested-priority">{preview.priority}</dd>
            <dt>Next steps</dt><dd><NextSteps steps={preview.next_steps} /></dd>
          </dl>
          <p>Apply replaces this task’s title, description, priority, and next steps.</p>
          <div className="actions">
            <button type="button" disabled={disabled} onClick={async () => {
              if (await apply(preview)) close();
            }}>Apply suggestion</button>
            <button type="button" className="secondary" disabled={disabled} onClick={close}>Discard</button>
          </div>
        </>
      : <form onSubmit={generate}>
          <p>Generating sends this task’s title and priority to Google Gemini. Its description is only sent if you include it.</p>
          <p>Google may use free-tier inputs to improve its products, depending on your <a href="https://aistudio.google.com/docs/terms">region and project terms</a>.</p>
          {task.description && <label className="suggestion-option">
            <input type="checkbox" checked={includeDescription} disabled={disabled || pending}
              onChange={event => setIncludeDescription(event.target.checked)} />
            Include description
          </label>}
          {pending && <p role="status">Generating suggestion…</p>}
          {error && <p className="error" role="alert">{error}</p>}
          <div className="actions">
            <button type="submit" disabled={disabled || pending}>Generate suggestion</button>
            <button type="button" className="secondary" onClick={close}>Cancel</button>
          </div>
        </form>}
  </section>;
}

function TaskEditor({ task, categories, disabled, save, cancel }: {
  task?: Task;
  categories: Category[];
  disabled: boolean;
  save: (fields: TaskFields) => Promise<boolean>;
  cancel: () => void;
}) {
  const titleField = useRef<HTMLInputElement>(null);
  const [category, setCategory] = useState(task?.category_id ?? null);
  const categoryId = categories.some(item => item.id === category) ? category : null;

  useEffect(() => {
    if (task) titleField.current?.focus();
  }, [task?.id]);

  useEffect(() => {
    if (categoryId === null) setCategory(null);
  }, [categoryId]);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const fields = new FormData(form);
    const saved = await save({
      title: String(fields.get('title')).trim(),
      description: String(fields.get('description')),
      priority: fields.get('priority') as Priority,
      category_id: categoryId,
    });
    if (saved && !task) {
      form.reset();
      setCategory(null);
    }
  }

  return (
    <section aria-labelledby="editor-title" className="panel editor">
      <h2 id="editor-title">{task ? 'Edit task' : 'New task'}</h2>
      <form onSubmit={submit}>
        <fieldset disabled={disabled}>
          <label htmlFor="title">Title</label>
          <input ref={titleField} id="title" name="title" required maxLength={160} pattern=".*\S.*"
            defaultValue={task?.title} placeholder="e.g. Draft the project brief" />
          <label htmlFor="description">Description <span>optional</span></label>
          <textarea id="description" name="description" maxLength={4000} rows={4}
            defaultValue={task?.description} placeholder="Add context or next steps" />
          <label htmlFor="priority">Priority</label>
          <select id="priority" name="priority" defaultValue={task?.priority ?? 'medium'}>
            <option value="low">Low</option><option value="medium">Medium</option><option value="high">High</option>
          </select>
          <label htmlFor="category">Category</label>
          <select id="category" value={categoryId ?? ''} onChange={event => setCategory(Number(event.target.value) || null)}>
            <option value="">Uncategorized</option>
            <CategoryOptions categories={categories} />
          </select>
          <div className="actions">
            <button type="submit">{task ? 'Save changes' : '+ Add task'}</button>
            {task && <button type="button" className="secondary" onClick={cancel}>Cancel</button>}
          </div>
        </fieldset>
      </form>
    </section>
  );
}

function CategoryPanel({ categories, disabled, save, remove }: {
  categories: Category[];
  disabled: boolean;
  save: (name: string, id?: number) => Promise<boolean>;
  remove: (category: Category) => Promise<boolean>;
}) {
  const [editingId, setEditingId] = useState<number>();
  const nameField = useRef<HTMLInputElement>(null);
  const editing = categories.find(category => category.id === editingId);

  useEffect(() => {
    if (editing) nameField.current?.focus();
    else setEditingId(undefined);
  }, [editing?.id]);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const name = String(new FormData(form).get('name')).trim();
    if (await save(name, editing?.id)) {
      form.reset();
      setEditingId(undefined);
    }
  }

  return (
    <section aria-labelledby="categories-title" className="panel">
      <h2 id="categories-title">Categories</h2>
      <form key={editing?.id ?? 'new'} onSubmit={submit}>
        <fieldset disabled={disabled}>
          <label htmlFor="category-name">{editing ? 'Rename category' : 'Category name'}</label>
          <input ref={nameField} id="category-name" name="name" required maxLength={80}
            pattern=".*\S.*" defaultValue={editing?.name} />
          <div className="actions">
            <button type="submit">{editing ? 'Save name' : 'Add category'}</button>
            {editing && <button type="button" className="secondary" onClick={() => setEditingId(undefined)}>Cancel</button>}
          </div>
        </fieldset>
      </form>
      {categories.length > 0 && <ul>
        {categories.map(category => <li className="category-row" key={category.id}>
          <span>{category.name}</span>
          <div className="actions">
            <button type="button" className="secondary" disabled={disabled}
              aria-label={'Rename category: ' + category.name} onClick={() => setEditingId(category.id)}>Rename</button>
            <button type="button" className="danger" disabled={disabled}
              aria-label={'Delete category: ' + category.name} onClick={async () => {
                if (await remove(category) && editingId === category.id) setEditingId(undefined);
              }}>Delete</button>
          </div>
        </li>)}
      </ul>}
    </section>
  );
}

function App() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [loadState, setLoadState] = useState<'loading' | 'ready' | 'failed'>('loading');
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [editingId, setEditingId] = useState<number>();
  const [categoryFilter, setCategoryFilter] = useState('all');
  const [priorityFilter, setPriorityFilter] = useState('all');
  const [statusFilter, setStatusFilter] = useState<TaskStatus>('all');
  const [suggestionsEnabled, setSuggestionsEnabled] = useState(false);
  const [suggestingId, setSuggestingId] = useState<number>();

  async function loadTasks() {
    setLoadState('loading');
    setError('');
    try {
      const [loadedTasks, loadedCategories] = await Promise.all([
        request<Task[]>('tasks'),
        request<Category[]>('categories'),
      ]);
      setTasks(loadedTasks);
      setCategories(loadedCategories.sort((left, right) => left.name.localeCompare(right.name)));
      setEditingId(current => loadedTasks.some(task => task.id === current) ? current : undefined);
      setCategoryFilter(current => Number(current) && !loadedCategories.some(category => category.id === Number(current))
        ? 'all' : current);
      setLoadState('ready');
    } catch {
      setLoadState('failed');
    }
  }

  useEffect(() => { void loadTasks(); }, []);
  useEffect(() => {
    request<{ enabled: boolean }>('suggestions/availability')
      .then(({ enabled }) => setSuggestionsEnabled(enabled))
      .catch(() => setSuggestionsEnabled(false));
  }, []);

  async function change(action: () => Promise<void>, success: string) {
    setSaving(true);
    setError('');
    setMessage('');
    try {
      await action();
      setMessage(success);
      return true;
    } catch (problem) {
      setError((problem as Error).message + ' Reload the list if the change could not be confirmed.');
      return false;
    } finally {
      setSaving(false);
    }
  }

  function replaceTask(updated: Task) {
    setTasks(current => current.map(task => task.id === updated.id ? updated : task));
  }

  const editing = tasks.find(task => task.id === editingId);
  const disabled = saving || loadState !== 'ready';
  const categoriesById = new Map(categories.map(category => [category.id, category.name]));
  const filteredTasks = tasks.filter(task =>
    (categoryFilter === 'all' || categoryFilter === (task.category_id === null ? 'none' : String(task.category_id))) &&
    (priorityFilter === 'all' || priorityFilter === task.priority) &&
    (statusFilter === 'all' || (statusFilter === 'completed') === task.completed)
  );

  return (
    <>
      <header className="top"><div className="top-inner">
        <span className="mark" aria-hidden="true">✓</span><span className="brand">Daymark</span>
        <span className="workspace">Personal workspace</span>
      </div></header>
      <main>
        <div className="hero"><h1>Your tasks</h1></div>
        <div className="feedback">
          <p role="status">{message}</p>
          {error && <div>
            <p className="error" role="alert">{error}</p>
            <button type="button" className="secondary" disabled={disabled} onClick={loadTasks}>Reload task list</button>
          </div>}
        </div>
        <div className="board">
          <section aria-labelledby="list-title" className="panel list">
            <div className="panel-head"><h2 id="list-title">Task list</h2>
              {loadState === 'ready' && <span className="count" aria-label={filteredTasks.length + ' matching tasks'}>{filteredTasks.length}</span>}
            </div>
            {loadState === 'loading' && <p role="status">Loading tasks…</p>}
            {loadState === 'failed' && <div role="alert">
              <p>Couldn’t load your tasks. Check that the backend is running.</p>
              <button type="button" className="secondary" onClick={loadTasks}>Try again</button>
            </div>}
            {loadState === 'ready' && <>
              <div className="filters" role="group" aria-label="Task filters">
                <div>
                  <label htmlFor="filter-status">Status</label>
                  <select id="filter-status" value={statusFilter} onChange={event => setStatusFilter(event.target.value as TaskStatus)}>
                    <option value="all">All statuses</option><option value="open">Open</option><option value="completed">Completed</option>
                  </select>
                </div>
                <div>
                  <label htmlFor="filter-priority">Priority</label>
                  <select id="filter-priority" value={priorityFilter} onChange={event => setPriorityFilter(event.target.value)}>
                    <option value="all">All priorities</option><option value="low">Low</option>
                    <option value="medium">Medium</option><option value="high">High</option>
                  </select>
                </div>
                <div>
                  <label htmlFor="filter-category">Category</label>
                  <select id="filter-category" value={categoryFilter} onChange={event => setCategoryFilter(event.target.value)}>
                    <option value="all">All categories</option><option value="none">Uncategorized</option>
                    <CategoryOptions categories={categories} />
                  </select>
                </div>
              </div>
              {filteredTasks.length === 0
                ? <div className="empty">
                    <span aria-hidden="true">✓</span>
                    <h3>{tasks.length ? 'No matching tasks' : 'No tasks yet'}</h3>
                    <p>{tasks.length ? 'Change or clear the filters.' : 'Add a task to get started.'}</p>
                    {(statusFilter !== 'all' || priorityFilter !== 'all' || categoryFilter !== 'all') &&
                      <button type="button" className="secondary" onClick={() => {
                        setStatusFilter('all');
                        setPriorityFilter('all');
                        setCategoryFilter('all');
                      }}>Clear filters</button>}
                  </div>
                : <ul>{filteredTasks.map(task => <li className="task-row" key={task.id}>
                    <div className="task-summary">
                      <div className="task-copy">
                        <h3>{task.title}</h3>
                        {task.description && <p>{task.description}</p>}
                        <p className="task-meta">{task.completed ? 'Completed' : 'Open'} · {categoriesById.get(task.category_id ?? 0) ?? 'Uncategorized'}</p>
                        {task.next_steps.length > 0 && <NextSteps steps={task.next_steps} />}
                      </div>
                      <span className={'priority ' + task.priority}>{task.priority}</span>
                    </div>
                    <div className="actions">
                      <button type="button" className="secondary" disabled={disabled || editingId === task.id}
                        aria-label={'Edit task: ' + task.title} onClick={() => {
                          if (suggestingId === task.id) setSuggestingId(undefined);
                          setEditingId(task.id);
                        }}>Edit</button>
                      <button type="button" className="secondary" disabled={disabled}
                        aria-label={(task.completed ? 'Reopen task: ' : 'Complete task: ') + task.title}
                        onClick={() => change(async () => {
                          replaceTask(await request<Task>('tasks/' + task.id, 'PATCH', { completed: !task.completed }));
                        }, task.completed ? 'Task reopened.' : 'Task completed.')}>{task.completed ? 'Reopen' : 'Complete'}</button>
                      <button type="button" className="danger" disabled={disabled}
                        aria-label={'Delete task: ' + task.title} onClick={() => {
                          if (!confirm('Delete task “' + task.title + '”?')) return;
                          void change(async () => {
                            await request('tasks/' + task.id, 'DELETE');
                            setTasks(current => current.filter(item => item.id !== task.id));
                            setEditingId(current => current === task.id ? undefined : current);
                            setSuggestingId(current => current === task.id ? undefined : current);
                          }, 'Task deleted.');
                        }}>Delete</button>
                      {suggestionsEnabled && <button type="button" className="secondary"
                        disabled={disabled || editingId === task.id} aria-expanded={suggestingId === task.id}
                        aria-label={'Suggest improvements: ' + task.title}
                        onClick={() => setSuggestingId(current => current === task.id ? undefined : task.id)}>
                        Suggest improvements
                      </button>}
                    </div>
                    {suggestionsEnabled && suggestingId === task.id && <SuggestionPanel
                      key={JSON.stringify([task.title, task.description, task.priority, task.next_steps])}
                      task={task} disabled={disabled} close={() => setSuggestingId(undefined)}
                      apply={suggestion => change(async () => {
                        replaceTask(await request<Task>('tasks/' + task.id, 'PATCH', suggestion));
                      }, 'Suggestion applied.')} />}
                  </li>)}</ul>}
            </>}
          </section>
          <div className="sidebar">
            <TaskEditor key={editing?.id ?? 'new'} task={editing} categories={categories} disabled={disabled}
              cancel={() => setEditingId(undefined)} save={fields => change(async () => {
                if (editing) {
                  replaceTask(await request<Task>('tasks/' + editing.id, 'PATCH', fields));
                  setEditingId(undefined);
                } else {
                  const created = await request<Task>('tasks', 'POST', fields);
                  setTasks(current => [created, ...current]);
                }
              }, editing ? 'Task updated.' : 'Task added.')} />
            <CategoryPanel categories={categories} disabled={disabled} save={(name, id) => change(async () => {
              const category = id === undefined ? await request<Category>('categories', 'POST', { name })
                : await request<Category>('categories/' + id, 'PATCH', { name });
              setCategories(current => [...current.filter(item => item.id !== category.id), category]
                .sort((left, right) => left.name.localeCompare(right.name)));
            }, id === undefined ? 'Category added.' : 'Category renamed.')} remove={async category => {
              if (!confirm('Delete category “' + category.name + '”? Its tasks will become uncategorized.')) return false;
              return change(async () => {
                await request('categories/' + category.id, 'DELETE');
                setCategories(current => current.filter(item => item.id !== category.id));
                setTasks(current => current.map(task => task.category_id === category.id ? { ...task, category_id: null } : task));
                setCategoryFilter(current => current === String(category.id) ? 'all' : current);
              }, 'Category deleted. Its tasks are now uncategorized.');
            }} />
          </div>
        </div>
      </main>
    </>
  );
}

createRoot(document.getElementById('root')!).render(<App />);
