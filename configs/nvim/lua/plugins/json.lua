return {
  -- Install prettier through Mason
  {
    "mason-org/mason.nvim",
    opts = { ensure_installed = { "prettier" } },
  },

  -- Format JSON with prettier, falling back to jq if prettier is unavailable
  {
    "stevearc/conform.nvim",
    opts = {
      formatters_by_ft = {
        json = { "prettier", "jq", stop_after_first = true },
        jsonc = { "prettier" },
        json5 = { "prettier" },
        -- Large or minified JSON is detected as "bigfile" by snacks.nvim;
        -- still format it (jq first, since it is much faster on big files)
        bigfile = function(bufnr)
          if vim.api.nvim_buf_get_name(bufnr):match("%.json$") then
            return { "jq", "prettier", stop_after_first = true }
          end
          return {}
        end,
      },
    },
  },
}
