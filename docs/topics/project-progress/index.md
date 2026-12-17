+++
title = "What I have done so far"
toc = []
components = ["nav", "filelinks"]
page_css = ["build-sheet.css"]
+++

## I built a task manager

<p class="bs-lead">Daymark helps me keep track of personal tasks on my computer.</p>

<div class="bs-checks r22">
  <div class="bs-check"><span class="bs-badge bs-ok">Tasks</span><h3>Add and update</h3><p>Create, edit, finish, reopen, or delete a task.</p></div>
  <div class="bs-check"><span class="bs-badge bs-ok">Groups</span><h3>Stay organized</h3><p>Put tasks into categories, or leave them uncategorized.</p></div>
  <div class="bs-check"><span class="bs-badge bs-ok">Find</span><h3>Filter the list</h3><p>Show tasks by category, priority, and whether they are done.</p></div>
  <div class="bs-check"><span class="bs-badge bs-ok">Saved</span><h3>Keep my work</h3><p>Tasks stay saved when I close and reopen the app.</p></div>
</div>

Read the [Daymark guide](task-manager.html) for a walkthrough. The app runs
locally; it is not available as a public web app.

## I added an optional AI helper

<p class="bs-lead">AI can suggest changes, but I choose what to keep.</p>

<div class="bs-flow" role="img" aria-label="Ask for a suggestion, review it, then apply it or discard it.">
  <div class="bs-node bs-teal"><b>Ask</b><small>Request a suggestion</small></div>
  <div class="bs-arrow"><span>Preview</span></div>
  <div class="bs-node bs-violet"><b>Review</b><small>Check the suggested changes</small></div>
  <div class="bs-arrow"><span>Choose</span></div>
  <div class="bs-node bs-orange"><b>Apply or discard</b><small>I decide what happens</small></div>
</div>

The helper can suggest a clearer title, description, priority, and next steps.
Nothing changes unless I choose **Apply**. The app still works if I do not set
up AI. I tested this feature with simulated AI replies, not a live AI service.

## I made a website to explain the project

<p class="bs-lead">The website explains what Daymark does and how I built it.</p>

I wrote a guide, added diagrams, and made this progress page. The site is public
and updates when new changes pass the website checks.

Open the [website home](index.html) to see the other pages. This website is
public; the Daymark app itself is not.

## I tested the main features

<p class="bs-lead">The checks covered task work, saved data, the AI preview, and the website.</p>

- I tested adding, changing, finishing, and deleting tasks, along with
  categories and filters.
- I checked that tasks are still there after reopening the app.
- I checked that AI suggestions can be reviewed, applied, or discarded using
  simulated replies.
- I checked that the website works on a computer and a phone-sized screen.

I have not tested a live AI connection or measured how fast the app is. The
remaining work is to test the live AI option and try setting up the app from
the beginning.
