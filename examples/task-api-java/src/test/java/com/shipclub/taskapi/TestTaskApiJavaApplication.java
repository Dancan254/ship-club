package com.shipclub.taskapi;

import org.springframework.boot.SpringApplication;

public class TestTaskApiJavaApplication {

	public static void main(String[] args) {
		SpringApplication.from(TaskApiJavaApplication::main).with(TestcontainersConfiguration.class).run(args);
	}

}
