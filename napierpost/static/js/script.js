document.addEventListener("DOMContentLoaded", () => {
  const signinForm = document.getElementById("signinForm");
  const signupForm = document.getElementById("signupForm");
  const postForm = document.getElementById("postForm");
  const commentForm = document.getElementById("commentForm");
  const fileInput = document.getElementById("postImage");
  const previewImg = document.getElementById("imagePreview");

  const isEmail = (v) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v);
  const minLen = (v, n) => v.trim().length >= n;

  const setError = (field, msg) => {
    field.classList.add("invalid");
    const err = field.closest(".field")?.querySelector(".error");
    if (err) err.textContent = msg;
  };

  const clearError = (field) => {
    field.classList.remove("invalid");
    const err = field.closest(".field")?.querySelector(".error");
    if (err) err.textContent = "";
  };

  const clearFormErrors = (form) => {
    form.querySelectorAll(".invalid").forEach(el => el.classList.remove("invalid"));
    form.querySelectorAll(".error").forEach(el => el.textContent = "");
  };

  const validateSignin = (e) => {
    clearFormErrors(signinForm);
    let ok = true;

    const email = signinForm.querySelector("#signinEmail");
    const pw = signinForm.querySelector("#signinPassword");

    if (!email.value.trim()) { setError(email, "Email is required."); ok = false; }
    else if (!isEmail(email.value)) { setError(email, "Please enter a valid email."); ok = false; }

    if (!pw.value) { setError(pw, "Password is required."); ok = false; }
    else if (!minLen(pw.value, 6)) { setError(pw, "Password must be at least 6 characters."); ok = false; }

    if (!ok) e.preventDefault();
  };

  const validateSignup = (e) => {
    clearFormErrors(signupForm);
    let ok = true;

    const username = signupForm.querySelector("#signupUsername");
    const email = signupForm.querySelector("#signupEmail");
    const pw = signupForm.querySelector("#signupPassword");
    const cpw = signupForm.querySelector("#signupConfirm");

    if (!username.value.trim()) { setError(username, "Username is required."); ok = false; }
    else if (!minLen(username.value, 3)) { setError(username, "Username must be at least 3 characters."); ok = false; }

    if (!email.value.trim()) { setError(email, "Email is required."); ok = false; }
    else if (!isEmail(email.value)) { setError(email, "Please enter a valid email."); ok = false; }

    if (!pw.value) { setError(pw, "Password is required."); ok = false; }
    else if (!minLen(pw.value, 6)) { setError(pw, "Password must be at least 6 characters."); ok = false; }

    if (!cpw.value) { setError(cpw, "Please confirm your password."); ok = false; }
    else if (cpw.value !== pw.value) { setError(cpw, "Passwords do not match."); ok = false; }

    if (!ok) e.preventDefault();
  };

  const validatePost = (e) => {
    clearFormErrors(postForm);
    let ok = true;

    const title = postForm.querySelector("#postTitle");
    const content = postForm.querySelector("#postContent");
    const category = postForm.querySelector("#postCategory");
    const date = postForm.querySelector("#postDate");
    const tags = postForm.querySelector("#postTags");

    if (!title.value.trim()) { setError(title, "Title is required."); ok = false; }
    else if (!minLen(title.value, 5)) { setError(title, "Title should be at least 5 characters."); ok = false; }

    if (!content.value.trim()) { setError(content, "Content is required."); ok = false; }
    else if (!minLen(content.value, 50)) { setError(content, "Content should be at least 50 characters."); ok = false; }

    if (!category.value) { setError(category, "Please choose a category."); ok = false; }

    if (date.value && isNaN(Date.parse(date.value))) { setError(date, "Please enter a valid date."); ok = false; }

    if (tags.value && tags.value.split(",").length > 8) {
      setError(tags, "Please limit tags to 8 or fewer.");
      ok = false;
    }

    if (fileInput && fileInput.files.length) {
      const f = fileInput.files[0];
      const allowed = ["image/jpeg","image/png","image/webp","image/gif"];
      if (!allowed.includes(f.type)) { setError(fileInput, "Image must be JPG, PNG, WEBP, or GIF."); ok = false; }
      if (f.size > 3 * 1024 * 1024) { setError(fileInput, "Image must be under 3MB."); ok = false; }
    }

    if (!ok) e.preventDefault();
  };

  const validateComment = (e) => {
    clearFormErrors(commentForm);
    let ok = true;
    const body = commentForm.querySelector("#commentBody");
    if (!body.value.trim()) { setError(body, "Comment cannot be empty."); ok = false; }
    else if (!minLen(body.value, 3)) { setError(body, "Comment is too short."); ok = false; }
    if (!ok) e.preventDefault();
  };

  if (signinForm) signinForm.addEventListener("submit", validateSignin);
  if (signupForm) signupForm.addEventListener("submit", validateSignup);
  if (postForm) postForm.addEventListener("submit", validatePost);
  if (commentForm) commentForm.addEventListener("submit", validateComment);

  const liveClear = (form) => {
    form.querySelectorAll("input, textarea, select").forEach(el => {
      el.addEventListener("input", () => clearError(el));
      el.addEventListener("change", () => clearError(el));
    });
  };

  if (signinForm) liveClear(signinForm);
  if (signupForm) liveClear(signupForm);
  if (postForm) liveClear(postForm);
  if (commentForm) liveClear(commentForm);

  if (fileInput && previewImg) {
    fileInput.addEventListener("change", () => {
      const f = fileInput.files[0];
      if (!f) return;
      const url = URL.createObjectURL(f);
      previewImg.src = url;
      previewImg.alt = "Selected image preview";
    });
  }
});