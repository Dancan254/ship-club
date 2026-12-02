package com.shipclub.taskapi.task.dto;

import com.shipclub.taskapi.task.Task;

public record TaskResponse(Long id, String title, boolean done) {

    public static TaskResponse from(Task task) {
        return new TaskResponse(task.getId(), task.getTitle(), task.isDone());
    }
}
