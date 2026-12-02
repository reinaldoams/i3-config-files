-- Show hidden files (dotfiles) and git-ignored files in the snacks.nvim explorer sidebar
return {
  "folke/snacks.nvim",
  opts = {
    picker = {
      sources = {
        explorer = {
          hidden = true,
          ignored = true,
        },
      },
    },
  },
}
