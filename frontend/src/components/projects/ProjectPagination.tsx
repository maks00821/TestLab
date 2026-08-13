interface ProjectPaginationProps {
  page: number;
  pages: number;
  total: number;
  onPageChange: (page: number) => void;
}

export function ProjectPagination({
  page,
  pages,
  total,
  onPageChange,
}: ProjectPaginationProps) {
  if (pages <= 1) {
    return (
      <div className="pagination-info">
        <span>Total: {total}</span>
      </div>
    );
  }

  return (
    <div className="pagination">
      <button
        type="button"
        className="btn btn-secondary"
        onClick={() => onPageChange(page - 1)}
        disabled={page <= 1}
      >
        Previous
      </button>

      <span className="pagination-status">
        Page {page} of {pages} · Total: {total}
      </span>

      <button
        type="button"
        className="btn btn-secondary"
        onClick={() => onPageChange(page + 1)}
        disabled={page >= pages}
      >
        Next
      </button>
    </div>
  );
}