# Public release gate

Keep repository private until all checks are complete. Review every reachable Git commit/ref, not just current files; prior heuristic scan is not sufficient. Review GitHub issues, actions logs and attachments. Use a history-aware secret scanner and manual review; rotate exposed credentials. Consider a separate sanitized public repository if historical content cannot be safely published. Verify third-party terms and rights, approve MIT license if desired, replace provisional language in README, add owner-approved license, and publish only anonymized imagery. Verify CI, fresh VM install, recovery and known limitations. Do not imply operator affiliation. Enable relevant repository security features. Only the owner should change visibility in Settings / Danger Zone after review.

GitHub visibility guide: https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility
MIT reference: https://choosealicense.com/licenses/mit/
