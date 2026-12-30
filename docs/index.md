---
hide:
  - navigation
  - toc
---

<div class="fct-hero" markdown>

![factotum logo](assets/logo.svg){ .fct-logo }

# factotum

one command starts your AI lead agent, set up for the client you are working for.

[get started](getting-started.md){ .md-button .md-button--primary }
[install](install.md){ .md-button }

</div>

<div class="fct-land">
<section class="fct-sec">
<div class="fct-tag">01 / clients</div>
<h2>one folder per client</h2>
<p class="fct-sub">settings, connectors, personality, workspace and projects live with the client. your work setup never leaks into your personal one.</p>
<div class="fct-clients">
<div class="fct-cl fct-kw"><h3>work</h3><p class="fct-cn">connectors: jira ok · slack ok</p><p class="fct-cp">work stays at work.</p></div>
<div class="fct-cl fct-kp"><h3>personal</h3><p class="fct-cn">connectors: github ok · linear reauth</p><p class="fct-cp">work orgs are blocked here.</p></div>
<div class="fct-cl fct-ks"><h3>side-project</h3><p class="fct-cn">connectors: github ok</p><p class="fct-cp">no standup required.</p></div>
</div>
<div class="fct-track"><div class="fct-dot"></div></div>
<div class="fct-sl">
<span>fct work &nbsp;→&nbsp; factotum: work</span>
<span>fct personal &nbsp;→&nbsp; factotum: personal</span>
<span>fct side-project &nbsp;→&nbsp; factotum: side-project</span>
</div>
</section>

<section class="fct-sec">
<div class="fct-tag">02 / plan first</div>
<h2>the lead plans, the groups build</h2>
<p class="fct-sub">design, planner, build, review, research, security, docs and triage each get one bounded job.
it never pushes, merges or touches outside systems without your yes.</p>
<div class="fct-tl">
<div class="fct-st" style="--i:0"><h3>plan</h3><p>openspec first, before any code.</p></div>
<div class="fct-st" style="--i:1"><h3>build</h3><p>one task at a time, tests first.</p></div>
<div class="fct-st" style="--i:2"><h3>review</h3><p>read-only, ranked by severity.</p></div>
<div class="fct-st fct-y" style="--i:3"><h3>your yes</h3><p>push, merge, deploy: you decide.</p></div>
<div class="fct-st" style="--i:4"><h3>ship</h3><p>then it gets archived.</p></div>
</div>
</section>

<section class="fct-sec">
<div class="fct-tag">03 / install</div>
<h2>three commands</h2>
<p class="fct-sub">then <code>fct work</code>, <code>fct personal</code>, or any client you name.</p>
<div class="fct-two">
<div class="fct-term"><div class="fct-bar"><i></i><i></i><i></i><span>stable</span></div>
<pre class="fct-pre"><span class="fct-pr">$ </span>brew install antch57/tap/factotum
<span class="fct-pr">$ </span>factotum setup
<span class="fct-pr">$ </span>fct &lt;client&gt;</pre></div>
<div class="fct-term"><div class="fct-bar"><i></i><i></i><i></i><span>beta</span></div>
<pre class="fct-pre"><span class="fct-pr">$ </span>brew install antch57/tap/factotum-beta
<span class="fct-pr">$ </span>factotum setup
<span class="fct-pr">$ </span>fct &lt;client&gt;</pre></div>
</div>
<p class="fct-sub">update with <code>factotum upgrade</code> (stable) or <code>factotum upgrade --beta</code>. list or switch installed versions with <code>factotum use</code>.</p>
<nav class="fct-foot" aria-label="more">
<a href="getting-started/">docs</a>
<a href="https://github.com/antch57/factotum">github</a>
<a href="https://github.com/antch57/factotum/releases">releases</a>
</nav>
</section>
</div>
