# FAQ & Troubleshooting Guide

## Frequently Asked Questions (FAQ)

### What formats are supported?

Currently, Vid2Doc supports **YouTube URLs** only. Future updates may support direct video file uploads (MP4, MOV).

### How long does processing take?

Processing time depends on the video length. Typically:

- A 5-minute video takes ~30 seconds.
- A 20-minute video takes ~2-3 minutes.

### Can I edit the generated tutorial?

Not directly in the app yet. However, you can download the content as a PDF or Markdown (coming soon) and edit it externally.

### Why did my job fail?

Common reasons include:

- Video is private or age-restricted (requires sign-in, which our bot cannot do).
- Video is too long (> 1 hour, depends on plan).
- Invalid URL format.

---

## Troubleshooting

### "Invalid URL" Error

**Problem**: You try to submit a video, but get an "Invalid URL" error.
**Solution**:

1. Ensure the URL starts with `https://www.youtube.com/`.
2. Check for extra spaces at the beginning or end.
3. Try standardizing the URL (e.g., use `youtube.com/watch?v=ID` instead of shorts `youtube.com/shorts/ID`).

### "Processing Failed"

**Problem**: The job starts but ends with "Status: Failed".
**Solution**:

1. Check if the YouTube video is still public.
2. Check if the video has captions/subtitles enabled (we use them for better accuracy).
3. Retry the job once.
4. If it persists, contact support with the **Job ID**.

### Dashboard Not Loading

**Problem**: You login but see a blank screen or spinner forever.
**Solution**:

1. Refresh the page (`Ctrl + R` / `Cmd + R`).
2. Clear your browser cache and cookies.
3. Try a different browser (Chrome usually works best).
4. Check your internet connection.

### Login Issues

**Problem**: "Invalid credentials"
**Solution**:

1. Verify Caps Lock is off.
2. Ensure you are using the correct email/username.
3. If you forgot your password, please contact support (Reset Password feature coming soon).

---

## Contact Support

If you cannot resolve your issue, email us at: `support@vid2doc.com`
Please include:

- Your username
- Description of the problem
- Screenshots (if applicable)
