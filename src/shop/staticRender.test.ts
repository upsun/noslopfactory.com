import { describe, expect, it } from 'vitest';
import { products } from '../test/catalog';
import { renderShopPage } from './staticRender';

const render = (path: string) =>
  renderShopPage(products, new URL(path, 'https://noslopfactory.com'));

describe('renderShopPage', () => {
  it('renders the product content as plain HTML', async () => {
    const html = await render('/shop/products/tee/');
    expect(html).toContain(
      '<h1 class="serif"><span class="visually-hidden">The agreement tee: </span>You’re absolutely right.</h1>',
    );
    expect(html).toContain('A test product.');
    expect(html).toContain('$32');
    expect(html).toContain('<li>Cotton</li>');
    expect(html).toContain('src="/products/right-black.webp" alt="Black tee"');
    expect(html).toContain('href="/shop/products/sticker/"');
    expect(html).not.toContain('href="/shop/products/tee/"');
  });

  it('renders the catalog with links to every product', async () => {
    const html = await render('/shop/');
    expect(html).toContain('href="/shop/products/tee/"');
    expect(html).toContain('href="/shop/products/sticker/"');
  });
});
