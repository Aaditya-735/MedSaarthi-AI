// One random session id per browser tab.
//
// The backend keeps chat history and report memory in a dictionary keyed by
// session_id. A hardcoded id would make every visitor share the same
// conversation, so each tab gets its own id instead.
//
// sessionStorage (not localStorage) is used on purpose: the id disappears when
// the tab closes, so medical context is not left behind on a shared computer.

const KEY = "medsaarthi-session-id";

const generateId = () =>
    typeof crypto !== "undefined" && crypto.randomUUID
        ? crypto.randomUUID()
        : `${Date.now()}-${Math.random().toString(36).slice(2)}`;

export const getSessionId = () => {
    try {
        let id = sessionStorage.getItem(KEY);
        if (!id) {
            id = generateId();
            sessionStorage.setItem(KEY, id);
        }
        return id;
    } catch {
        // Storage can be blocked (private mode). Fall back to a per-load id.
        return generateId();
    }
};
