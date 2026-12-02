package com.shipclub.taskapi.task;

import com.shipclub.taskapi.task.dto.CreateTaskRequest;
import com.shipclub.taskapi.task.dto.TaskResponse;
import com.shipclub.taskapi.task.dto.UpdateTaskRequest;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class TaskService {

    private final TaskRepository taskRepository;

    public TaskService(TaskRepository taskRepository) {
        this.taskRepository = taskRepository;
    }

    @Transactional
    public TaskResponse create(CreateTaskRequest request) {
        return TaskResponse.from(taskRepository.save(new Task(request.title())));
    }

    @Transactional(readOnly = true)
    public TaskResponse findById(Long id) {
        return TaskResponse.from(findTask(id));
    }

    @Transactional
    public TaskResponse update(Long id, UpdateTaskRequest request) {
        Task task = findTask(id);
        task.setDone(request.done());
        return TaskResponse.from(taskRepository.save(task));
    }

    private Task findTask(Long id) {
        return taskRepository.findById(id).orElseThrow(() -> new TaskNotFoundException(id));
    }
}
