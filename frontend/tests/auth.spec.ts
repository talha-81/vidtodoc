import { test, expect } from '@playwright/test';

test.describe('User Journey', () => {
    test('complete flow: register -> login -> dashboard -> create', async ({ page }) => {
        test.setTimeout(60000); // Give Firefox more time for the full flow

        // 1. Register
        await page.goto('/register');
        await page.waitForLoadState('networkidle');

        const uniqueId = Date.now();
        const username = `testuser_${uniqueId}`;
        const email = `test_${uniqueId}@example.com`;
        const password = 'Password123!';

        await page.getByTestId('username-input').fill(username);
        await page.getByTestId('email-input').fill(email);
        await page.getByTestId('password-input').fill(password);
        await page.getByTestId('confirm-password-input').fill(password);

        await page.getByTestId('submit-button').click();

        // Check for potential error messages
        await expect(page.getByText('Registration failed')).not.toBeVisible();
        await expect(page.getByText('Login failed')).not.toBeVisible();

        // 2. Should redirect to Dashboard after successful registration
        // Increased timeout for redirection and lazy component loading
        await expect(page).toHaveURL(/\/dashboard/, { timeout: 30000 });
        await expect(page.getByTestId('welcome-message')).toBeVisible({ timeout: 20000 });
        await expect(page.getByTestId('welcome-message')).toContainText(username);

        // 3. Navigate to Create Tutorial
        await page.getByTestId('new-tutorial-button').click();
        await expect(page).toHaveURL(/\/create-tutorial/, { timeout: 20000 });

        // 4. Verify elements on Create Tutorial page
        // Wait for components to be lazy-loaded
        await expect(page.getByTestId('video-url-input')).toBeVisible({ timeout: 15000 });
        await expect(page.getByTestId('video-submit-button')).toBeVisible();
    });

    test('login flow', async ({ page }) => {
        await page.goto('/login');
        await page.waitForLoadState('networkidle');

        await expect(page.getByTestId('login-heading')).toBeVisible({ timeout: 15000 });
        await expect(page.getByTestId('username-input')).toBeVisible();
        await expect(page.getByTestId('password-input')).toBeVisible();
        await expect(page.getByTestId('submit-button')).toBeVisible();
    });
});
