import { useMutation, useQuery } from "@tanstack/react-query";
import { useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from "react";
import { NavLink, useNavigate, useParams } from "react-router";
import { Answer } from "../components/Answer";
import { Button, ErrorMessage, inputStyle } from "../components/ui";
import { useOrganization } from "../layouts/OrganizationLayout";
import { api, postJson } from "../services/api";
import { queryClient } from "../services/queryClient";
import type { Conversation, ConversationSummary, Feedback } from "../types/conversations";

export default function ChatPage() {
  const { organization_id: id } = useOrganization();
  const { conversationId } = useParams();
  const history = useQuery({
    queryKey: [id, "conversations"],
    queryFn: () => api<ConversationSummary[]>(`/organizations/${id}/conversations`),
  });

  return (
    <div className="grid gap-10 lg:grid-cols-[1fr_13rem]">
      {/* The key gives every conversation its own fresh state. */}
      <Chat key={conversationId ?? "new"} organizationId={id} conversationId={conversationId} />
      <nav aria-label="Conversations" className="text-sm">
        <NavLink to={`/org/${id}/chat`} end className="font-medium underline underline-offset-4">
          New conversation
        </NavLink>
        <ErrorMessage error={history.error} />
        <ul className="mt-4 flex flex-col gap-1">
          {history.data?.map((conversation) => (
            <li key={conversation.id}>
              <NavLink
                to={`/org/${id}/chat/${conversation.id}`}
                title={conversation.title}
                className="block truncate rounded px-2 py-1.5 hover:bg-slate-200 aria-[current=page]:bg-brand/10 aria-[current=page]:font-medium dark:hover:bg-slate-800 dark:aria-[current=page]:bg-brand-light/15"
              >
                {conversation.title}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>
    </div>
  );
}

function Chat({ organizationId, conversationId }: { organizationId: string; conversationId?: string }) {
  const navigate = useNavigate();
  const [question, setQuestion] = useState("");
  const end = useRef<HTMLDivElement>(null);
  const list = [organizationId, "conversations"];
  const base = `/organizations/${organizationId}/conversations`;
  const address = `${base}/${conversationId}`;

  const conversation = useQuery({
    queryKey: [...list, conversationId],
    queryFn: () => api<Conversation>(address),
    enabled: conversationId !== undefined,
  });
  const ask = useMutation({
    mutationFn: (text: string) =>
      postJson<Conversation>(conversationId ? `${address}/messages` : base, { question: text }),
    onSuccess: (reply) => {
      queryClient.setQueryData([...list, reply.id], reply);
      return queryClient.invalidateQueries({ queryKey: list, exact: true });
    },
  });
  const rate = useMutation({
    mutationFn: ({ messageId, feedback }: { messageId: string; feedback: Feedback }) =>
      api(`${address}/messages/${messageId}/feedback`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ feedback }),
      }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: [...list, conversationId] }),
  });
  const remove = useMutation({
    mutationFn: () => api(address, { method: "DELETE" }),
    onSuccess: async () => {
      await navigate(`/org/${organizationId}/chat`);
      queryClient.removeQueries({ queryKey: [...list, conversationId] });
      await queryClient.invalidateQueries({ queryKey: list, exact: true });
    },
  });

  const messages = conversation.data?.messages ?? [];
  useEffect(() => {
    if (messages.length > 0 || ask.isPending) end.current?.scrollIntoView?.({ block: "nearest" });
  }, [messages.length, ask.isPending]);

  function send(event?: FormEvent) {
    event?.preventDefault();
    const text = question.trim();
    if (!text || ask.isPending) return;
    setQuestion("");
    ask.mutate(text, {
      // These run only if the person is still looking at this conversation.
      onSuccess: (reply) => {
        if (!conversationId) void navigate(`/org/${organizationId}/chat/${reply.id}`, { replace: true });
      },
      onError: () => setQuestion(text), // so nobody has to type it again
    });
  }

  function onKeyDown(event: KeyboardEvent) {
    // Enter sends and Shift+Enter makes a new line. isComposing: still choosing a character.
    if (event.key !== "Enter" || event.shiftKey || event.nativeEvent.isComposing) return;
    event.preventDefault();
    send();
  }

  return (
    <section className="min-w-0">
      <div className="flex items-start justify-between gap-4">
        <h1 className="text-3xl font-semibold tracking-tight break-words">
          {conversation.data?.title ?? "Ask your documents"}
        </h1>
        {conversation.data && (
          <Button
            look="secondary"
            disabled={remove.isPending || ask.isPending}
            onClick={() => confirm("Delete this conversation? This can't be undone.") && remove.mutate()}
          >
            Delete
          </Button>
        )}
      </div>
      {!conversationId && (
        <p className="mt-4 text-slate-600 dark:text-slate-400">
          Answers come only from documents you may read. Open the source to check an answer before you rely on it.
        </p>
      )}
      <ErrorMessage error={conversation.error ?? remove.error} />
      {conversation.isLoading && <p className="mt-8">Loading…</p>}

      <ol className="mt-8 flex flex-col gap-6">
        {messages.map((message) => (
          <li key={message.id}>
            {message.role === "user" ? (
              <Question text={message.content} />
            ) : (
              <Answer
                message={message}
                documentsAddress={`/org/${organizationId}/documents`}
                onFeedback={(feedback) => rate.mutate({ messageId: message.id, feedback })}
              />
            )}
          </li>
        ))}
        {ask.isPending && (
          <li>
            <Question text={ask.variables} />
            <p role="status" className="mt-6 animate-pulse">Reading your documents…</p>
          </li>
        )}
      </ol>
      <ErrorMessage error={ask.error ?? rate.error} />

      {!conversation.error && (
        <form onSubmit={send} className="mt-8">
          <label htmlFor="question" className="text-sm font-medium">Your question</label>
          <textarea
            id="question"
            rows={3}
            maxLength={500}
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            onKeyDown={onKeyDown}
            className={`mt-1 block w-full ${inputStyle}`}
          />
          <div className="mt-3 flex items-center gap-4">
            <Button disabled={ask.isPending || !question.trim()}>Ask</Button>
            <span className="text-sm text-slate-600 dark:text-slate-400">
              Each question is answered on its own.
            </span>
          </div>
        </form>
      )}
      <div ref={end} />
    </section>
  );
}

function Question({ text }: { text: string }) {
  return (
    <p className="ml-auto w-fit max-w-[85%] rounded-lg bg-brand px-4 py-2 break-words whitespace-pre-wrap text-white shadow-[0_8px_14px_-6px_rgb(8_44_49/0.5)]">
      {text}
    </p>
  );
}
