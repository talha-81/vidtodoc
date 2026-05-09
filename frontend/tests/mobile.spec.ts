import { test, expect } from '@playwright/test';

test.describe('Mobile Responsiveness', () => {
    test.beforeEach(async ({ page }) => {
        await page.goto('/');
    });

    test('hamburger menu visibility depends on viewport', async ({ page }) => {
        // Check viewport width
        const viewportSize = page.viewportSize();
        if (!viewportSize) return;

        // If width is >= 768px (md breakpoint), hamburger is hidden, check for desktop nav instead
        if (viewportSize.width >= 768) {
            const desktopNav = page.locator('nav.hidden.md\\:flex');
            await expect(desktopNav).toBeVisible();

            // Ensure hamburger is NOT visible
            const menuButton = page.locator('button:has(svg path[d="M4 6h16M4 12h16M4 18h16"])');
            await expect(menuButton).toBeHidden();
            return;
        }

        // If width < 768px, check hamburger
        const menuButton = page.locator('button:has(svg path[d="M4 6h16M4 12h16M4 18h16"])');
        await expect(menuButton).toBeVisible();

        // Click to open
        await menuButton.click();

        // Check if menu items are visible
        await expect(page.getByText('Home').last()).toBeVisible();
        await expect(page.getByText('About').last()).toBeVisible();

        // Check for Sign In button (since we are not logged in)
        await expect(page.getByText('Sign In').last()).toBeVisible();
    });

    test('no horizontal scroll on landing page', async ({ page }) => {
        // Check body width vs viewport width
        const bodyWidth = await page.evaluate(() => document.body.scrollWidth);
        const viewportWidth = await page.evaluate(() => window.innerWidth);

        // Allow valid floating point differences
        expect(bodyWidth).toBeLessThanOrEqual(viewportWidth + 1);
    });

    test('hero section scales correctly', async ({ page }) => {
        const heading = page.getByRole('heading', { level: 1 });
        await expect(heading).toBeVisible();

        // Ensure text is readable
        const fontSize = await heading.evaluate((el) => window.getComputedStyle(el).fontSize);
        console.log(`Heading font size: ${fontSize}`);
        expect(parseInt(fontSize)).toBeGreaterThan(20);
    });
});
