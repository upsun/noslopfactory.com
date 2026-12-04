import { Effect, Option } from 'effect';
import { renderToString } from 'foldkit/experimental/server';
import type { Product } from '../lib/catalog';
import { Flags, init, view } from './main';

/**
 * Renders a shop page at build time with the same view the browser runs, so
 * search engines read the page without JavaScript. The browser program then
 * replaces this markup with an identical tree. The render assumes an empty
 * cart, because the saved cart lives in the visitor's browser.
 */
export const renderShopPage = (
  products: ReadonlyArray<Product>,
  url: URL,
): Promise<string> =>
  renderToString(
    { Flags, routing: true, init, view },
    {
      url: url.href,
      isHydratable: false,
      flags: {
        products,
        maybeSavedCart: Option.none(),
        maybeSavedOrder: Option.none(),
        cartStorage: 'Available',
        orderStorage: 'Available',
      },
    },
  ).pipe(
    Effect.map(({ html }) => html),
    Effect.runPromise,
  );
