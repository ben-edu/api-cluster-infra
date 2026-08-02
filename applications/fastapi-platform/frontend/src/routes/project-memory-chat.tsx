import { createFileRoute } from "@tanstack/react-router"
import ProjectMemoryChat from "../pages/ProjectMemoryChat"

export const Route = createFileRoute("/project-memory-chat")({
  component: ProjectMemoryChat,
})
