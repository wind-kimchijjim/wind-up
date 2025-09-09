package com.project.back;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class ExController {

    @GetMapping("/")
    public String hello() {
        return "Hello, Spring!";
    }
}

