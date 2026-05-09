import { test, expect } from '@playwright/test';

test('landing page renders correctly', async ({ page }) => {
    await page.goto('/');
    await expect(page).toHaveTitle(/Vid2Doc/);
    await expect(page.getByText('Transform YouTube into')).toBeVisible();
    await expect(page.getByRole('button', { name: /Get Started Free/i })).toBeVisible();
});

test('navigation to login page', async ({ page }) => {
    await page.goto('/');
    await page.getByText('Sign In').first().click();
    await expect(page).toHaveURL(/\/login/);
    await expect(page.getByText(/Welcome back/i)).toBeVisible();
});
