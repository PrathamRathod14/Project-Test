+++
title = "My Documentation Kit work"
toc = []
components = ["nav", "filelinks"]
page_css = ["build-sheet.css"]
+++

## My main work was testing the Documentation Kit

<p class="bs-lead">I used Daymark as a sample project to learn how the kit turns project documents into a checked, published website.</p>

<div class="bs-flow" role="img" aria-label="I write project documentation in Markdown. The pinned kit builds and checks it, then GitHub Pages publishes the HTML site.">
  <div class="bs-node bs-teal"><b>My documents</b><small>Markdown files</small></div>
  <div class="bs-arrow"><span>Build</span></div>
  <div class="bs-node bs-violet"><b>Documentation Kit</b><small>Shared builder and checks</small></div>
  <div class="bs-arrow"><span>Publish</span></div>
  <div class="bs-node bs-orange"><b>Website</b><small>HTML on GitHub Pages</small></div>
</div>

I pinned the kit in the project so its tools and page design use a known
version. I wrote project documents in Markdown, configured the site pages and
navigation, and used the kit to build the public HTML site. The HTML is
generated from the Markdown rather than edited by hand.

## I tried the kit's page and reader features

<p class="bs-lead">I used shared components to make the project easier to read and explore.</p>

I made a project guide and a Daymark walkthrough. I used the kit's chapter
reader, four interactive diagrams, controls for comparing different views, and
three slide summaries. The diagrams show how the app saves work and how its
optional AI helper works. The Daymark app gave me real examples to explain,
but building its features was not the main goal of my work.

## I checked the pages and learned how the kit behaves

<p class="bs-lead">I checked both the generated pages and how readers use them.</p>

- I ran the site build, checked that generated pages were up to date, and ran
  strict document and link checks.
- I checked that enabling the reader did not change the page's text or links.
- I reviewed desktop and phone layouts, two-page reading, keyboard focus,
  reduced motion, printing, and pages with JavaScript disabled.
- On Windows, I set `PYTHONUTF8=1` to avoid a text-encoding problem. New
  uncommitted pages need a draft build; the full publish check uses committed
  documents.
- One shared kit test uses a Linux-only function, so it could not run on
  Windows. In WSL, 635 of 636 kit tests passed; one was skipped because the
  test environment ran as root. The project's own docs build and checks passed
  on Windows.

The [kit evaluation record](docs.topics.task-manager.task-manager.md.html#documentation-kit-evaluation)
has the detailed test results and limitations.

## The result is a working public documentation site

<p class="bs-lead">The project now publishes its checked documentation as a website.</p>

GitHub Pages publishes the site after the documentation checks pass. The
[website home](index.html) links to the project guide and Daymark walkthrough.
The Daymark app itself is still local and is not published.

I did not measure app performance or test a live AI connection. A fresh setup
and complete workflow review are still remaining work.
