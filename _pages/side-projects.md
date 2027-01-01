---
layout: page
permalink: /side-projects/
title: side-projects
description:
nav: true
nav_order: 3
---

<!-- _pages/side-projects.md: the list is in _data/side_projects.yml -->

<div class="publications side-projects">
  {% for group in site.data.side_projects %}
    <h2 class="bibliography">{{ group.kind }}</h2>
    <ol class="bibliography">
      {% for project in group.projects %}
        <li>
          <div class="row">
            <div class="col col-sm-2 abbr">
              <abbr class="badge rounded w-100">{{ group.badge }}</abbr>
              {% assign teaser = project.teaser | prepend: '/assets/img/publication_preview/' %}
              {% include moving_preview.liquid name=teaser alt=project.name %}
            </div>
            <div id="{{ project.key }}" class="col-sm-8">
              <div class="title">
                {{- project.name }}
                {% if project.name_ja %}({{ project.name_ja }}){% endif -%}
              </div>
              <div class="author">{{ project.about }}</div>
              <div class="periodical"><em>Built with {{ project.built_with }}</em>, {{ project.year }}</div>
              <div class="links">
                <a href="{{ project.play }}" class="btn btn-sm z-depth-0" role="button">Play</a>
                {% if project.github %}
                  <a href="{{ project.github }}" class="btn btn-sm z-depth-0" role="button">GitHub</a>
                {% endif %}
              </div>
            </div>
          </div>
        </li>
      {% endfor %}
    </ol>
  {% endfor %}
</div>
