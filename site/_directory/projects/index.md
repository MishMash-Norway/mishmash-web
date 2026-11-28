---
layout: page
title: Projects
permalink: /projects/
---

Projects in the MishMash directory, with related people, institutions, tags, and work package (WP) mappings.

{% assign all_projects = site.directory | where: "type", "project" | where_exp: "project", "project.name" | sort: "title" %}

## PhD/Postdoc Projects

<ul>
{% for project in all_projects %}{% assign project_status = project.status | default: "active" %}{% assign project_parent = project.parent | default: "" %}{% if project_status == "active" and project_parent == "" and project.tags contains "PhD Project" %}
  <li><a href="{{ project.url | relative_url }}">{{ project.title | default: project.name }}</a>{% if project.wps and project.wps.size > 0 %}<span> — {{ project.wps | join: ", " }}</span>{% endif %}</li>
  {% assign subprojects = all_projects | where_exp: "candidate", "candidate.parent == project.slug" %}
  {% for subproject in subprojects %}{% assign subproject_status = subproject.status | default: "active" %}{% if subproject_status == "active" %}
  <li class="project-subproject"><a href="{{ subproject.url | relative_url }}">{{ subproject.title | default: subproject.name }}</a>{% if subproject.wps and subproject.wps.size > 0 %}<span> — {{ subproject.wps | join: ", " }}</span>{% endif %}</li>
  {% endif %}{% endfor %}
{% endif %}{% endfor %}
</ul>

## Seed Funded Projects

<ul>
{% for project in all_projects %}{% assign project_status = project.status | default: "active" %}{% assign project_parent = project.parent | default: "" %}{% if project_status == "active" and project_parent == "" and project.tags contains "Seed Funding" %}
  <li><a href="{{ project.url | relative_url }}">{{ project.title | default: project.name }}</a>{% if project.wps and project.wps.size > 0 %}<span> — {{ project.wps | join: ", " }}</span>{% endif %}</li>
  {% assign subprojects = all_projects | where_exp: "candidate", "candidate.parent == project.slug" %}
  {% for subproject in subprojects %}{% assign subproject_status = subproject.status | default: "active" %}{% if subproject_status == "active" %}
  <li class="project-subproject"><a href="{{ subproject.url | relative_url }}">{{ subproject.title | default: subproject.name }}</a>{% if subproject.wps and subproject.wps.size > 0 %}<span> — {{ subproject.wps | join: ", " }}</span>{% endif %}</li>
  {% endif %}{% endfor %}
{% endif %}{% endfor %}
</ul>

## Other Projects

<ul>
{% for project in all_projects %}{% assign project_status = project.status | default: "active" %}{% assign project_parent = project.parent | default: "" %}{% unless project.tags contains "PhD Project" or project.tags contains "Seed Funding" %}{% if project_status == "active" and project_parent == "" %}
  <li><a href="{{ project.url | relative_url }}">{{ project.title | default: project.name }}</a>{% if project.wps and project.wps.size > 0 %}<span> — {{ project.wps | join: ", " }}</span>{% endif %}</li>
  {% assign subprojects = all_projects | where_exp: "candidate", "candidate.parent == project.slug" %}
  {% for subproject in subprojects %}{% assign subproject_status = subproject.status | default: "active" %}{% if subproject_status == "active" %}
  <li class="project-subproject"><a href="{{ subproject.url | relative_url }}">{{ subproject.title | default: subproject.name }}</a>{% if subproject.wps and subproject.wps.size > 0 %}<span> — {{ subproject.wps | join: ", " }}</span>{% endif %}</li>
  {% endif %}{% endfor %}
{% endif %}{% endunless %}{% endfor %}
</ul>

## Completed Projects

<ul>
{% for project in all_projects %}{% assign project_status = project.status | default: "active" %}{% if project_status == "completed" %}
  <li><a href="{{ project.url | relative_url }}">{{ project.title | default: project.name }}</a>{% if project.wps and project.wps.size > 0 %}<span> — {{ project.wps | join: ", " }}</span>{% endif %}</li>
{% endif %}{% endfor %}
</ul>
