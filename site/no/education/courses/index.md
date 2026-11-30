---
layout: page
lang: nb
title: Kurs på tvers av partnerne
permalink: /no/education/courses/
description: "En begynnerliste over relevante kurs ved MishMash sine partnerinstitusjoner."
translation_url: /education/courses/
translation:
  automatic: false
custom_css: /assets/css/courses.css
---

Denne katalogen begynner med kurs som er foreslått fra det norske DBH-kursregisteret for 2025. Arbeidspakken for utdanning vurderer hvilke kurs som passer og om de er tilgjengelige. Listen er ikke uttømmende, og kurset kan kreve godkjenning fra den studerendes egen institusjon.

Tallene kommer fra DBH. DBH-dataene gir ikke direkte lenker til kurs-sider, så hvert kurs peker til institusjonen som tilbyr det.

<div class="course-directory-controls">
  <label for="course-search">Søk</label>
  <input id="course-search" type="search" placeholder="Tittel, kode eller stikkord">
  <label for="course-level">Nivå</label>
  <select id="course-level">
    <option value="">Alle nivåer</option>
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
    <p><strong>{{ course.code }}</strong> · {{ course.level | capitalize }} · {{ course.credits }} studiepoeng · {{ course.language }}</p>
    <p>{% if institution %}<a href="{{ institution.url | relative_url }}">{{ institution.name }}</a>{% else %}{{ course.institution }}{% endif %}{% if course.level == "phd" %} · <span lang="en">PhD</span>{% endif %}</p>
    <p>{% for wp in course.work_packages %}{% if forloop.index > 1 %}, {% endif %}{{ wp }}{% endfor %}</p>
  </article>
{% endfor %}
</div>

<p id="course-empty" hidden>Ingen kurs passer filtrene.</p>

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
