---
layout: page
title: Courses across the partners
permalink: /education/courses/
description: "A starting directory of relevant courses at MishMash partner institutions."
translation_url: /no/education/courses/
custom_css: /assets/css/courses.css
---

This directory starts with courses proposed from the Norwegian DBH course register for 2025. The education work package is reviewing the scope and availability of courses. The list is not exhaustive, and a course may require approval from the student's home institution.

The figures come from DBH. Direct course-page links are not yet available in DBH data, so each course points to the institution that offers it.

<div class="course-directory-controls">
  <label for="course-search">Search</label>
  <input id="course-search" type="search" placeholder="Title, code or tag">
  <label for="course-level">Level</label>
  <select id="course-level">
    <option value="">All levels</option>
    <option value="bachelor">Bachelor</option>
    <option value="master">Master</option>
    <option value="phd">PhD</option>
  </select>
</div>

<div class="course-directory" id="course-directory">
{% for course in site.data.courses %}
  {% assign institution = site.directory | where: "type", "institution" | where: "slug", course.institution | first %}
  {% assign course_search = course.code | append: ' ' | append: course.title %}
  {% for tag in course.tags %}{% assign course_search = course_search | append: ' ' | append: tag %}{% endfor %}
  <article class="course-directory-item" data-level="{{ course.level | escape }}" data-search="{{ course_search | downcase | escape }}">
    <h2>{{ course.title }}</h2>
    <p><strong>{{ course.code }}</strong> · {{ course.level | capitalize }} · {{ course.credits }} credits · {{ course.language }}</p>
    <p>{% if institution %}<a href="{{ institution.url | relative_url }}">{{ institution.name }}</a>{% else %}{{ course.institution }}{% endif %}</p>
    <p>{% for wp in course.work_packages %}{% if forloop.index > 1 %}, {% endif %}{{ wp }}{% endfor %}</p>
  </article>
{% endfor %}
</div>

<p id="course-empty" hidden>No courses match the filters.</p>

<script>
(function () {
  var search = document.getElementById('course-search');
  var level = document.getElementById('course-level');
  var items = Array.prototype.slice.call(document.querySelectorAll('.course-directory-item'));
  var empty = document.getElementById('course-empty');
  function filterCourses() {
    var query = search.value.trim().toLowerCase();
    var shown = 0;
    items.forEach(function (item) {
      var levelMatch = !level.value || item.dataset.level === level.value;
      var searchMatch = !query || item.dataset.search.indexOf(query) !== -1;
      var visible = levelMatch && searchMatch;
      item.hidden = !visible;
      if (visible) shown += 1;
    });
    empty.hidden = shown !== 0;
  }
  search.addEventListener('input', filterCourses);
  level.addEventListener('change', filterCourses);
})();
</script>
