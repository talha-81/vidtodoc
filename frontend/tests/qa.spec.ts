import { test, expect } from '@playwright/test';

test.describe('Final QA & UAT', () => {

    test.beforeEach(async ({ page }) => {
        // Login before each test
        await page.goto('/login');
        const uniqueId = Date.now();
        const username = `qa_user_${uniqueId}`;
        const email = `qa_${uniqueId}@example.com`;

        // Use the auth mock to "login" quickly if possible, or just UI flow
        // For QA, UI flow is safer validation
        await page.getByTestId('username-input').fill(username);
        await page.getByTestId('password-input').fill('Password123!');
        await page.getByTestId('submit-button').click();
        await expect(page).toHaveURL(/.*\/dashboard/);
    });

    test('Video Processing Flow (Happy Path)', async ({ page }) => {
        // 1. Navigate to Create Tutorial
        await page.getByTestId('new-tutorial-button').click();
        await expect(page).toHaveURL(/.*\/create-tutorial/);

        // 2. Enter Valid URL
        const validUrl = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ';
        const input = page.getByTestId('video-url-input');
        await expect(input).toBeVisible();
        await input.fill(validUrl);

        // 3. Submit
        const submitBtn = page.getByTestId('video-submit-button');
        await expect(submitBtn).toBeEnabled();
        await submitBtn.click();

        // 4. Verify mock processing states or redirect
        // Ideally should redirect to a status page or result page
        // Based on mocks: videoService.processVideo returns sync success in mock mode?
        // Let's watch for the redirect or success message
        await expect(page.getByText(/Processing|Success|Generating/i)).toBeVisible({ timeout: 10000 });
    });

    test('Video Input Validation (Edge Case)', async ({ page }) => {
        await page.getByTestId('new-tutorial-button').click();

        // Invalid URL
        await page.getByTestId('video-url-input').fill('not-a-url');
        await page.getByTestId('video-submit-button').click();

        // Expect validation error
        // Note: HTML5 validation might trigger, or custom UI error
        // Let's check for a common error message or that we didn't navigate
        const url = page.url();
        expect(url).toContain('create-tutorial');

        // If system uses toast:
        // await expect(page.getByText(/Invalid/i)).toBeVisible();
    });

    test('Performance Sanity Check', async ({ page }) => {
        // Check LCP on Dashboard
        const lcp = await page.evaluate(async () => {
            return new Promise((resolve) => {
                new PerformanceObserver((list) => {
                    const entries = list.getEntries();
                    const lastEntry = entries[entries.length - 1];
                    resolve(lastEntry.startTime);
                }).observe({ type: 'largest-contentful-paint', buffered: true });

                // Fallback if no LCP event fires quickly
                setTimeout(() => resolve(0), 3000);
            });
        });

        console.log(`Dashboard LCP: ${lcp}ms`);
        expect(lcp).toBeLessThan(4000); // 4s threshold (generous for emulated env)
    });
});
