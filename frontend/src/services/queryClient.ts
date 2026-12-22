import { QueryClient } from "@tanstack/react-query";

// Remembers what the API sent, so pages can share it and refresh it.
export const queryClient = new QueryClient({
  defaultOptions: { queries: { retry: false } },
});
