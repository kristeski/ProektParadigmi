The Bootstrap assets used by the Math Quiz application are intentionally
not bundled in this repository. Bootstrap is a large third‑party
dependency and downloading it within this environment is restricted.

To use the application offline with full Bootstrap styling:

1. Download the compiled Bootstrap files (CSS and JavaScript) from the
   official Bootstrap CDN or the GitHub releases page. For example,
   you can visit https://getbootstrap.com and download the compiled
   CSS and JS under the “Download” section. Alternatively, if you
   have internet access, you can copy `bootstrap.min.css` and
   `bootstrap.bundle.min.js` from the CDN:

   - CSS: https://cdn.jsdelivr.net/npm/bootstrap@5/dist/css/bootstrap.min.css
   - JS:  https://cdn.jsdelivr.net/npm/bootstrap@5/dist/js/bootstrap.bundle.min.js

2. Create the following directories inside the project if they do not
   exist:

   ```
   math_quiz_app/quiz/static/quiz/bootstrap/css
   math_quiz_app/quiz/static/quiz/bootstrap/js
   ```

3. Save the downloaded `bootstrap.min.css` into
   `math_quiz_app/quiz/static/quiz/bootstrap/css/` and save
   `bootstrap.bundle.min.js` into
   `math_quiz_app/quiz/static/quiz/bootstrap/js/`.

Once these files are in place, the application will serve them
locally and no network access will be required for Bootstrap.