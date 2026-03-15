# Deploying FinanceIQ So Others Can Use It

You have **two parts** to deploy:
1. **Frontend** (React) → **Netlify** (free)
2. **Backend** (FastAPI) → **Render** (free tier) — Netlify doesn’t run Python backends

---

## Step 1: Deploy the backend to Render

1. Go to [render.com](https://render.com) and sign up (free).
2. Click **New** → **Web Service**.
3. Connect your GitHub repo (or upload the project).
4. Configure:
   - **Name:** `financeiq-api` (or any name)
   - **Root Directory:** leave blank or `backend`
   - **Runtime:** `Python 3`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. If your repo root is the whole project, set **Root Directory** to `backend` so Render runs commands inside `backend/`.
6. Click **Create Web Service**. Wait for the first deploy.
7. Copy your backend URL, e.g. `https://financeiq-api.onrender.com`.

---

## Step 2: Deploy the frontend to Netlify

1. Go to [netlify.com](https://netlify.com) and sign up (free).
2. **Add new site** → **Import an existing project** → connect your Git provider and select the repo.
3. Configure:
   - **Base directory:** `frontend`
   - **Build command:** `npm run build` (Netlify may auto-detect from `netlify.toml`)
   - **Publish directory:** `frontend/dist` (or `dist` if base directory is `frontend`)
4. **Environment variables** (Site settings → Environment variables):
   - **Key:** `VITE_API_URL`
   - **Value:** your backend URL from Step 1, e.g. `https://financeiq-api.onrender.com`
   - (No trailing slash.)
5. Save and trigger a **Deploy** (or push to Git to auto-deploy).

Your app will be at `https://your-site-name.netlify.app`. Share that link; login is **demo** / **demo123**.

**Note:** On Render’s free tier, the backend sleeps after ~15 minutes of no use. The first login after that may take 30–60 seconds; after that it’s fast.

---

## Summary

| Part      | Where   | URL you get                          |
|----------|---------|--------------------------------------|
| Backend  | Render  | `https://something.onrender.com`     |
| Frontend | Netlify | `https://something.netlify.app`      |

Set **VITE_API_URL** on Netlify to the Render URL so the frontend talks to your backend.

---

## Deploy without Git (manual upload)

**Backend (Render):**  
Create a new Web Service, leave “Connect repository” and instead use **Manual Deploy** and upload a zip of your `backend` folder (with `main.py`, `requirements.txt`, etc.).

**Frontend (Netlify):**  
1. Locally run: `cd frontend` then `npm run build`.  
2. In Netlify: **Add new site** → **Deploy manually** → drag and drop the `frontend/dist` folder.  
3. Set **VITE_API_URL** in Netlify **Site settings** → **Environment variables** and redeploy (or build locally with `VITE_API_URL=https://your-api.onrender.com npm run build` and upload `dist` again).

---

## CORS

The backend already allows all origins. If you later restrict CORS, add your Netlify URL (e.g. `https://your-site.netlify.app`) to the allowed origins in `backend/main.py`.
